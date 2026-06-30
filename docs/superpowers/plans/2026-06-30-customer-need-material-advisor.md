# Customer Need Material Advisor Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a deterministic customer-need advisor that recommends FPC material families from customer problem descriptions.

**Architecture:** Add a focused Python rule engine for material advice, expose it through two HTTP endpoints, and add a compact advisor panel to the existing desktop workbench and mobile 客户 tab. Keep product search and learning-loop APIs independent.

**Tech Stack:** Python standard library, SQLite-backed app server, vanilla HTML/CSS/JavaScript, `unittest`, Playwright smoke checks.

---

## File Structure

- Create `material_learning/advisor.py`: local rules, presets, and `advise_material(text)`.
- Create `tests/test_advisor.py`: rule-engine tests.
- Modify `material_learning/app_server.py`: add `/api/advice` and `/api/advice-presets`.
- Create `tests/test_advisor_api.py`: helper and HTTP route tests.
- Modify `web/index.html`: add advisor hooks in the workspace.
- Modify `web/app.js`: render advisor, handle chips, fetch recommendations, connect search terms to product library.
- Modify `web/app.css`: advisor panel, chips, recommendation sections, mobile layout.
- Update `README.md`: describe the customer-need advisor.

## Task 1: Advisor Rule Engine

**Files:**
- Create: `material_learning/advisor.py`
- Create: `tests/test_advisor.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_advisor.py`:

```python
import unittest

from material_learning.advisor import advise_material, advice_presets


class AdvisorTest(unittest.TestCase):
    def test_line_protection_recommends_coverlay(self):
        advice = advise_material("客户要保护线路，要求绝缘防氧化，开窗稳定")

        self.assertEqual(advice["primary_family"], "覆盖膜 / Coverlay")
        self.assertIn("保护线路", advice["why"])
        self.assertIn("覆盖膜", advice["search_terms"])

    def test_stiffener_peeling_recommends_pi_stiffener_and_adhesive(self):
        advice = advise_material("客户说连接器位置补强脱落，插拔后翘起来")

        self.assertEqual(advice["primary_family"], "PI补强 / Stiffener")
        self.assertIn("纯胶 / Bonding Sheet", advice["secondary_families"])
        self.assertIn("压合温度", " ".join(advice["questions"]))

    def test_layer_bonding_recommends_pure_adhesive(self):
        advice = advise_material("多层软板层间粘结，纯胶压合后要可靠")

        self.assertEqual(advice["primary_family"], "纯胶 / Bonding Sheet")
        self.assertIn("层间粘结", advice["why"])

    def test_dynamic_bending_recommends_fccl(self):
        advice = advise_material("客户做动态弯折，担心弯折断线和尺寸稳定")

        self.assertEqual(advice["primary_family"], "FCCL / 基材")
        self.assertIn("弯折次数", " ".join(advice["questions"]))

    def test_glue_overflow_returns_process_risk(self):
        advice = advise_material("客户反馈覆盖膜压合后溢胶流胶")

        self.assertIn("溢胶", " ".join(advice["risk_checks"]))
        self.assertIn("覆盖膜", advice["search_terms"])

    def test_empty_input_returns_helpful_empty_result(self):
        advice = advise_material("")

        self.assertEqual(advice["primary_family"], "待判断")
        self.assertIn("描述客户应用", advice["why"])

    def test_advice_presets_returns_common_chips(self):
        presets = advice_presets()

        self.assertIn("补强脱落", presets["problems"])
        self.assertIn("动态弯折", presets["intents"])


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
python -m unittest tests.test_advisor -v
```

Expected: import fails because `material_learning.advisor` does not exist.

- [ ] **Step 3: Implement advisor module**

Create `material_learning/advisor.py` with:

```python
from __future__ import annotations


FAMILIES = {
    "coverlay": {
        "name": "覆盖膜 / Coverlay",
        "keywords": ["保护线路", "绝缘", "防氧化", "开窗", "覆盖", "coverlay", "cvl"],
        "why": "客户重点在保护线路、绝缘或开窗覆盖，优先判断覆盖膜 / CVL。",
        "questions": ["PI厚度和胶厚要求是多少？", "开窗尺寸和对位公差是多少？", "压合后是否要求低溢胶？"],
        "risks": ["确认覆盖膜胶系、开窗偏位、溢胶和耐焊性。"],
        "terms": ["覆盖膜", "Coverlay", "CVL", "低溢胶"],
        "topics": ["覆盖膜结构", "PI膜+胶层", "开窗与压合"],
        "docs": ["TDS", "MSDS", "RoHS", "SGS"],
    },
    "stiffener": {
        "name": "PI补强 / Stiffener",
        "keywords": ["补强", "连接器", "金手指", "插拔", "焊盘支撑", "硬度", "stiffener", "翘起来"],
        "why": "客户重点在局部机械支撑或插拔区域可靠性，优先判断补强材料。",
        "questions": ["补强位置是连接器、焊盘还是金手指？", "补强材料是PI、FR4还是钢片？", "压合温度、压力、时间和表面处理条件是什么？"],
        "risks": ["确认补强脱落是否来自胶膜、压合条件、表面处理或厚度匹配。"],
        "terms": ["补强片", "PI stiffener", "FR4补强", "钢片补强"],
        "topics": ["PI补强", "局部硬度", "贴合位置"],
        "docs": ["TDS", "RoHS", "SGS"],
    },
    "adhesive": {
        "name": "纯胶 / Bonding Sheet",
        "keywords": ["粘结", "层间", "贴合", "压合", "纯胶", "bonding", "bondply", "sheet adhesive", "脱落"],
        "why": "客户重点在层间粘结、贴补强或压合可靠性，优先判断纯胶 / Bonding Sheet。",
        "questions": ["用于层间粘结还是贴补强？", "要求环氧胶还是丙烯酸胶？", "压合温度、压力、时间和流胶控制要求是什么？"],
        "risks": ["确认起泡、分层、压不实、溢胶是否与胶系和压合窗口相关。"],
        "terms": ["纯胶", "Bonding Sheet", "Bondply", "Sheet Adhesive"],
        "topics": ["环氧胶", "丙烯酸胶", "压合窗口"],
        "docs": ["TDS", "MSDS", "RoHS"],
    },
    "fccl": {
        "name": "FCCL / 基材",
        "keywords": ["基材", "铜箔", "fccl", "无胶", "尺寸稳定", "动态弯折", "弯折断线", "ra铜", "ed铜"],
        "why": "客户重点在动态弯折、尺寸稳定或线路基材可靠性，优先判断FCCL / 基材。",
        "questions": ["静态弯折还是动态弯折？弯折次数和半径是多少？", "铜箔要求RA铜还是ED铜？", "是否要求无胶基材和高尺寸稳定性？"],
        "risks": ["确认总厚度、铜箔类型、弯折半径和中性层设计。"],
        "terms": ["FCCL", "无胶基材", "2L FCCL", "3L FCCL", "RA铜"],
        "topics": ["2L/3L FCCL", "Adhesiveless FCCL", "动态弯折"],
        "docs": ["TDS", "RoHS", "IPC相关资料"],
    },
}

PROBLEM_RISKS = {
    "起泡": "起泡常与压合排气、胶系、含水率和工艺窗口相关。",
    "分层": "分层需要确认剥离强度、表面处理、胶层和压合条件。",
    "压不实": "压不实需要确认温度、压力、时间、叠构和材料流动性。",
    "溢胶": "溢胶需要确认胶厚、开窗、压合窗口和低流胶等级。",
    "流胶": "流胶需要确认胶系、胶厚、开窗设计和压合条件。",
    "补强脱落": "补强脱落需要同时检查补强材料、纯胶/胶层、表面处理和压合条件。",
    "弯折断线": "弯折断线需要检查FCCL、铜箔类型、总厚度、弯折半径和线路设计。",
}

PRESETS = {
    "intents": ["动态弯折", "静态弯折", "保护线路", "贴补强", "层间粘结", "耐高温"],
    "problems": ["起泡", "分层", "溢胶", "补强脱落", "弯折断线", "开窗偏位"],
}
```

Implement scoring and output:

```python
def advice_presets() -> dict:
    return PRESETS

def _contains(text: str, keyword: str) -> bool:
    return keyword.lower() in text.lower()

def advise_material(text: str) -> dict:
    source = str(text or "").strip()
    if not source:
        return {
            "query": source,
            "primary_family": "待判断",
            "secondary_families": [],
            "score": 0,
            "why": "请描述客户应用、材料用途或问题现象，例如保护线路、贴补强、层间粘结、动态弯折、溢胶或分层。",
            "questions": ["客户产品应用是什么？", "当前遇到的问题现象是什么？", "需要保护、粘结、补强还是选择基材？"],
            "risk_checks": [],
            "search_terms": [],
            "learning_topics": ["FPC材料体系"],
            "document_needs": [],
            "matches": [],
        }
    scored = []
    for key, family in FAMILIES.items():
        score = sum(1 for keyword in family["keywords"] if _contains(source, keyword))
        if score:
            scored.append((score, key, family))
    if not scored:
        scored.append((1, "coverlay", FAMILIES["coverlay"]))
    scored.sort(key=lambda item: (-item[0], item[1]))
    primary_score, primary_key, primary = scored[0]
    secondary = [family["name"] for _, key, family in scored[1:3] if key != primary_key]
    if primary_key == "stiffener" and "纯胶 / Bonding Sheet" not in secondary:
        secondary.append("纯胶 / Bonding Sheet")
    risk_checks = list(primary["risks"])
    for keyword, risk in PROBLEM_RISKS.items():
        if _contains(source, keyword) and risk not in risk_checks:
            risk_checks.append(risk)
    return {
        "query": source,
        "primary_family": primary["name"],
        "secondary_families": secondary,
        "score": primary_score,
        "why": primary["why"],
        "questions": primary["questions"],
        "risk_checks": risk_checks,
        "search_terms": primary["terms"],
        "learning_topics": primary["topics"],
        "document_needs": primary["docs"],
        "matches": [{"family": family["name"], "score": score} for score, _, family in scored],
    }
```

- [ ] **Step 4: Run advisor tests**

Run:

```powershell
python -m unittest tests.test_advisor -v
```

Expected: all tests pass.

- [ ] **Step 5: Commit**

```powershell
git add material_learning/advisor.py tests/test_advisor.py
git commit -m "feat: add FPC material advisor rules"
```

## Task 2: Advisor API

**Files:**
- Modify: `material_learning/app_server.py`
- Create: `tests/test_advisor_api.py`

- [ ] **Step 1: Write failing API tests**

Create `tests/test_advisor_api.py`:

```python
import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

from material_learning.app_server import MaterialLearningHandler, build_advice_payload, build_advice_presets_payload
from material_learning.store import MaterialStore


class AdvisorApiTest(unittest.TestCase):
    def get_json(self, store, path):
        def factory(*handler_args, **handler_kwargs):
            return MaterialLearningHandler(*handler_args, store=store, cards=[], **handler_kwargs)

        server = ThreadingHTTPServer(("127.0.0.1", 0), factory)
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            with urlopen(f"http://127.0.0.1:{server.server_port}{path}", timeout=5) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)

    def test_build_advice_payload(self):
        payload = build_advice_payload("客户说补强脱落")

        self.assertEqual(payload["advice"]["primary_family"], "PI补强 / Stiffener")

    def test_advice_route_returns_recommendation(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()

            status, body = self.get_json(store, f"/api/advice?q={quote('客户说补强脱落')}")

            self.assertEqual(status, 200)
            self.assertEqual(body["advice"]["primary_family"], "PI补强 / Stiffener")

    def test_advice_presets_route(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()

            status, body = self.get_json(store, "/api/advice-presets")

            self.assertEqual(status, 200)
            self.assertIn("动态弯折", body["presets"]["intents"])

    def test_empty_advice_is_helpful(self):
        payload = build_advice_payload("")

        self.assertEqual(payload["advice"]["primary_family"], "待判断")
        self.assertIn("描述客户应用", payload["advice"]["why"])


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
python -m unittest tests.test_advisor_api -v
```

Expected: fails because API helpers do not exist.

- [ ] **Step 3: Implement API helpers and routes**

In `material_learning/app_server.py`, import:

```python
from .advisor import advice_presets, advise_material
```

Add helpers:

```python
def build_advice_payload(query: str) -> dict:
    return {"advice": advise_material(query)}

def build_advice_presets_payload() -> dict:
    return {"presets": advice_presets()}
```

In `do_GET`, before `/api/search`, add:

```python
if parsed.path == "/api/advice":
    query = parse_qs(parsed.query).get("q", [""])[0]
    return self._json(build_advice_payload(query))
if parsed.path == "/api/advice-presets":
    return self._json(build_advice_presets_payload())
```

- [ ] **Step 4: Run API tests**

Run:

```powershell
python -m unittest tests.test_advisor_api tests.test_advisor tests.test_product_library_api -v
```

Expected: tests pass.

- [ ] **Step 5: Commit**

```powershell
git add material_learning/app_server.py tests/test_advisor_api.py
git commit -m "feat: add material advisor api"
```

## Task 3: Advisor UI

**Files:**
- Modify: `web/index.html`
- Modify: `web/app.js`
- Modify: `web/app.css`

- [ ] **Step 1: Add HTML hooks**

In `web/index.html`, add a customer advisor panel after `statusPanel` and before `resultArea`:

```html
<section id="advisorPanel" class="advisor-panel" aria-label="客户需求诊断">
  <div class="advisor-input">
    <label for="advisorInput">
      <strong>客户需求诊断</strong>
      <span>输入客户应用、问题或选型要求</span>
    </label>
    <textarea id="advisorInput" rows="2" placeholder="例如：客户说连接器位置补强脱落，插拔后翘起来"></textarea>
    <button id="advisorButton" type="button">诊断</button>
  </div>
  <div id="advisorChips" class="advisor-chips"></div>
  <div id="advisorResult" class="advisor-result"></div>
</section>
```

- [ ] **Step 2: Add JS state and renderers**

In `web/app.js`, extend `els`:

```javascript
advisorInput: document.querySelector("#advisorInput"),
advisorButton: document.querySelector("#advisorButton"),
advisorChips: document.querySelector("#advisorChips"),
advisorResult: document.querySelector("#advisorResult"),
```

Add functions:

```javascript
function renderAdvisor(advice) {
  const terms = (advice.search_terms || []).map((term) =>
    `<button type="button" data-advice-search="${escapeHtml(term)}">${escapeHtml(term)}</button>`
  ).join("");
  els.advisorResult.innerHTML = `
    <article class="advisor-card">
      <div class="panel-head">
        <strong>${escapeHtml(advice.primary_family)}</strong>
        <span class="meta">Score ${escapeHtml(advice.score)}</span>
      </div>
      <p>${escapeHtml(advice.why)}</p>
      <div class="advisor-columns">
        <section><b>追问客户</b><ul>${(advice.questions || []).map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul></section>
        <section><b>风险确认</b><ul>${(advice.risk_checks || []).map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul></section>
        <section><b>产品库搜索</b><div class="advisor-term-list">${terms}</div></section>
      </div>
    </article>`;
}

async function runAdvisor(text = els.advisorInput.value.trim()) {
  const response = await fetch(`/api/advice?q=${encodeURIComponent(text)}`);
  const payload = await response.json();
  renderAdvisor(payload.advice);
  setStatus("ready", "诊断完成", payload.advice.primary_family);
}

async function loadAdvisorPresets() {
  const response = await fetch("/api/advice-presets");
  const payload = await response.json();
  const values = [...(payload.presets?.intents || []), ...(payload.presets?.problems || [])];
  els.advisorChips.innerHTML = values.map((item) =>
    `<button type="button" data-advice-chip="${escapeHtml(item)}">${escapeHtml(item)}</button>`
  ).join("");
}
```

Add listeners:

```javascript
els.advisorButton.addEventListener("click", () => runAdvisor());

els.advisorInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) runAdvisor();
});
```

In document click handler:

```javascript
const adviceChip = event.target.closest("[data-advice-chip]");
const adviceSearch = event.target.closest("[data-advice-search]");
if (adviceChip) {
  els.advisorInput.value = `${els.advisorInput.value} ${adviceChip.dataset.adviceChip}`.trim();
  await runAdvisor();
  return;
}
if (adviceSearch) {
  els.input.value = adviceSearch.dataset.adviceSearch;
  await search();
  await loadProductLibrary(adviceSearch.dataset.adviceSearch);
  return;
}
```

Call `loadAdvisorPresets()` on startup.

- [ ] **Step 3: Add mobile customer tab integration**

In `renderProductMobile(product)`, append an advisor summary to `customers`:

```javascript
${els.advisorResult.innerHTML ? `<article class="panel insight-card">${els.advisorResult.innerHTML}</article>` : ""}
```

Keep the main advisor panel visible on mobile above results; CSS will make it compact.

- [ ] **Step 4: Add CSS**

Add:

```css
.advisor-panel {
  display: grid;
  gap: 8px;
  margin-bottom: 12px;
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 10px;
  background: var(--surface);
}

.advisor-input {
  display: grid;
  grid-template-columns: 180px minmax(220px, 1fr) 90px;
  gap: 8px;
  align-items: center;
}

.advisor-input label span {
  display: block;
  color: var(--muted);
  font-size: 12px;
}

.advisor-input textarea {
  min-height: 44px;
  resize: vertical;
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 8px 10px;
  color: var(--ink);
}

.advisor-input button,
.advisor-chips button,
.advisor-term-list button {
  min-height: 32px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--surface);
  color: var(--ink);
  font-weight: 700;
}

.advisor-input button {
  border-color: var(--accent);
  background: var(--accent);
  color: #fff;
}

.advisor-chips,
.advisor-term-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.advisor-card {
  border-top: 1px solid var(--border);
  padding-top: 10px;
}

.advisor-columns {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}

.advisor-columns ul {
  margin: 6px 0 0;
  padding-left: 18px;
}
```

In mobile media query:

```css
.advisor-input {
  grid-template-columns: 1fr;
}

.advisor-columns {
  grid-template-columns: 1fr;
}
```

- [ ] **Step 5: Run checks**

Run:

```powershell
node --check web\app.js
python -m unittest discover -s tests -v
```

Expected: no JS syntax errors and all tests pass.

- [ ] **Step 6: Commit**

```powershell
git add web/index.html web/app.js web/app.css
git commit -m "feat: add customer need advisor ui"
```

## Task 4: Documentation And Final Verification

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Update README**

Add:

```markdown
## Customer Need Advisor

Use the 客户需求诊断 panel to type customer applications or problem symptoms such as 补强脱落, 动态弯折, 保护线路, 层间粘结, 起泡, 分层, or 溢胶. The advisor returns a material family direction, follow-up questions, risk checks, and product-library search terms.
```

- [ ] **Step 2: Full verification**

Run:

```powershell
python -m unittest discover -s tests -v
Get-ChildItem -LiteralPath 'material_learning' -Filter '*.py' | ForEach-Object { python -m py_compile $_.FullName }
node --check web\app.js
```

Expected: tests pass, Python compiles, JS syntax passes.

- [ ] **Step 3: Real server smoke**

Restart server with real files and verify:

```powershell
Invoke-WebRequest -UseBasicParsing 'http://127.0.0.1:8787/api/advice?q=客户说补强脱落'
```

Expected JSON contains `PI补强 / Stiffener` and `纯胶 / Bonding Sheet`.

- [ ] **Step 4: Browser smoke**

Use Playwright:

```javascript
await page.goto("http://127.0.0.1:8787/");
await page.fill("#advisorInput", "客户说补强脱落，连接器位置插拔后翘起来");
await page.click("#advisorButton");
const text = await page.locator("body").innerText();
if (!text.includes("PI补强") || !text.includes("纯胶") || !text.includes("压合温度")) {
  throw new Error("advisor smoke failed");
}
```

Mobile:

```javascript
await mobile.goto("http://127.0.0.1:8787/");
await mobile.fill("#advisorInput", "动态弯折担心弯折断线");
await mobile.click("#advisorButton");
const text = await mobile.locator("body").innerText();
if (!text.includes("FCCL") || !text.includes("弯折次数")) {
  throw new Error("mobile advisor smoke failed");
}
```

- [ ] **Step 5: Commit and push**

```powershell
git add README.md
git commit -m "docs: describe customer need advisor"
git push origin main
```

## Self-Review

- Spec coverage: Task 1 covers deterministic rule engine and presets; Task 2 covers API; Task 3 covers desktop/mobile UI; Task 4 covers docs and real browser verification.
- Placeholder scan: no unfinished placeholders or vague implementation steps remain.
- Type consistency: API response uses `advice`, `primary_family`, `secondary_families`, `questions`, `risk_checks`, `search_terms`, `learning_topics`, and `document_needs` consistently.
