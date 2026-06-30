# Learning Loop Product Library Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add persistent learning status, a dense product library API/UI, and summary progress so the material assistant becomes a daily learning workbench.

**Architecture:** Extend the existing SQLite `MaterialStore` with a small `learning_status` table and product-list read models. Keep workbook import unchanged. Add API endpoints in `material_learning/app_server.py`, then enhance `web/app.js` and `web/app.css` to render a desktop product table and mobile product list while keeping existing search behavior stable.

**Tech Stack:** Python standard library HTTP server, SQLite, vanilla HTML/CSS/JavaScript, `unittest`, Playwright browser smoke checks through Node.

---

## File Structure

- Modify `material_learning/store.py`: schema, learning status methods, product row methods, computed document state helpers.
- Modify `material_learning/app_server.py`: add `/api/products`, `/api/product`, `/api/learning-summary`, `/api/set-learning-status`.
- Modify `web/index.html`: add product-library container hooks and learning summary hooks.
- Modify `web/app.js`: fetch summaries/products, render table/list, row selection, learning status control.
- Modify `web/app.css`: dense table, status chips, learning controls, responsive mobile list.
- Add/modify `tests/test_learning_status.py`: store-level learning status and summary tests.
- Add/modify `tests/test_product_library_api.py`: endpoint/payload tests through helper functions.
- Modify `tests/test_app_server.py`: preserve search behavior and exact product lookup behavior.
- Update `README.md`: mention learning status and product library.

## Task 1: Store Learning Status

**Files:**
- Modify: `material_learning/store.py`
- Create: `tests/test_learning_status.py`

- [ ] **Step 1: Write failing learning-status tests**

Add `tests/test_learning_status.py`:

```python
import tempfile
import unittest
from pathlib import Path

from material_learning.store import MaterialStore
from tests.test_store import PRODUCT


class LearningStatusTest(unittest.TestCase):
    def test_set_and_get_learning_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_products([PRODUCT])

            store.set_learning_status("AUJ2001", "learning")
            status = store.learning_status_for_code("AUJ2001")

            self.assertEqual(status["internal_code"], "AUJ2001")
            self.assertEqual(status["status"], "learning")
            self.assertEqual(status["review_count"], 1)

    def test_rejects_invalid_learning_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()

            with self.assertRaisesRegex(ValueError, "Invalid learning status"):
                store.set_learning_status("AUJ2001", "done-ish")

    def test_missing_learning_status_defaults_to_new(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()

            status = store.learning_status_for_code("AUJ2001")

            self.assertEqual(status["status"], "new")
            self.assertEqual(status["review_count"], 0)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```powershell
python -m unittest tests.test_learning_status -v
```

Expected: fails because `set_learning_status` and `learning_status_for_code` do not exist.

- [ ] **Step 3: Implement learning status table and methods**

In `MaterialStore.ensure_schema()`, add:

```sql
CREATE TABLE IF NOT EXISTS learning_status (
    internal_code TEXT PRIMARY KEY,
    status TEXT NOT NULL,
    review_count INTEGER NOT NULL,
    last_reviewed_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_learning_status_status ON learning_status(status);
```

Add constants and methods to `material_learning/store.py`:

```python
VALID_LEARNING_STATUSES = {"new", "learning", "reviewing", "mastered"}

def learning_status_for_code(self, internal_code: str) -> dict:
    code = str(internal_code or "").strip()
    with closing(self._connect()) as conn:
        row = conn.execute(
            """
            SELECT internal_code, status, review_count, last_reviewed_at, updated_at
            FROM learning_status
            WHERE internal_code = ?
            """,
            (code,),
        ).fetchone()
    if row:
        return dict(row)
    return {
        "internal_code": code,
        "status": "new",
        "review_count": 0,
        "last_reviewed_at": "",
        "updated_at": "",
    }

def set_learning_status(self, internal_code: str, status: str) -> dict:
    code = str(internal_code or "").strip()
    value = str(status or "").strip()
    if value not in VALID_LEARNING_STATUSES:
        raise ValueError(f"Invalid learning status: {value}")
    with closing(self._connect()) as conn:
        current = conn.execute(
            "SELECT review_count FROM learning_status WHERE internal_code = ?",
            (code,),
        ).fetchone()
        review_count = int(current["review_count"]) + 1 if current else 1
        conn.execute(
            """
            INSERT INTO learning_status (
                internal_code, status, review_count, last_reviewed_at, updated_at
            ) VALUES (
                ?, ?, ?, datetime('now'), datetime('now')
            )
            ON CONFLICT(internal_code) DO UPDATE SET
                status=excluded.status,
                review_count=excluded.review_count,
                last_reviewed_at=excluded.last_reviewed_at,
                updated_at=excluded.updated_at
            """,
            (code, value, review_count),
        )
        conn.commit()
    return self.learning_status_for_code(code)
```

- [ ] **Step 4: Run store learning tests**

Run:

```powershell
python -m unittest tests.test_learning_status -v
```

Expected: 3 tests pass.

- [ ] **Step 5: Commit**

```powershell
git add material_learning/store.py tests/test_learning_status.py
git commit -m "feat: add persistent learning status"
```

## Task 2: Product Library Read Model

**Files:**
- Modify: `material_learning/store.py`
- Modify: `tests/test_learning_status.py`

- [ ] **Step 1: Write failing product library tests**

Append to `LearningStatusTest`:

```python
    def test_product_rows_include_learning_movement_and_document_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_products([PRODUCT])
            store.save_movements([
                {
                    "internal_code": "AUJ2001",
                    "period": "2026-06",
                    "opening_qty": 1,
                    "in_qty": 2,
                    "out_qty": 3,
                    "closing_qty": 4,
                    "safety_stock": 0,
                    "warning": "",
                }
            ])
            store.save_documents([
                {
                    "file_path": str(Path(tmp) / "AUJ2001 MSDS.pdf"),
                    "file_name": "AUJ2001 MSDS.pdf",
                    "document_type": "MSDS",
                    "report_date": "2026",
                    "status": "ready",
                    "customer_ready": "false",
                }
            ])
            store.set_learning_status("AUJ2001", "reviewing")

            rows = store.product_rows(limit=10)

            self.assertEqual(rows[0]["internal_code"], "AUJ2001")
            self.assertEqual(rows[0]["movement"]["closing_qty"], 4)
            self.assertEqual(rows[0]["learning_status"]["status"], "reviewing")
            self.assertEqual(rows[0]["document_state"], "ready")

    def test_product_rows_filter_by_learning_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            other = dict(PRODUCT, internal_code="BUJ3001", product_name="KTS-OTHER")
            store.save_products([PRODUCT, other])
            store.set_learning_status("BUJ3001", "mastered")

            rows = store.product_rows(status="mastered", limit=10)

            self.assertEqual([row["internal_code"] for row in rows], ["BUJ3001"])
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m unittest tests.test_learning_status -v
```

Expected: fails because `product_rows` does not exist.

- [ ] **Step 3: Implement product row helpers**

Add helper methods in `MaterialStore`:

```python
def _document_state_for_product(self, conn: sqlite3.Connection, product: dict) -> str:
    terms = [
        product.get("internal_code", ""),
        product.get("product_name", ""),
        product.get("supplier", ""),
        product.get("category", ""),
    ]
    docs_by_id = {}
    for term in terms:
        text = f"%{str(term or '').strip()}%"
        for row in conn.execute(
            """
            SELECT document_id, status, customer_ready
            FROM documents
            WHERE file_name LIKE ? OR document_type LIKE ?
            """,
            (text, text),
        ).fetchall():
            docs_by_id[row["document_id"]] = dict(row)
    docs = list(docs_by_id.values())
    if not docs:
        return "missing"
    if any(doc["customer_ready"] == "true" for doc in docs):
        return "customer_ready"
    if any(doc["status"] == "ready" for doc in docs):
        return "ready"
    return "needs_extraction"
```

Add `product_rows()`:

```python
def product_rows(self, query: str = "", category: str = "", status: str = "", limit: int = 80) -> list[dict]:
    safe_limit = max(1, min(int(limit or 80), 200))
    filters = []
    params: list[str | int] = []
    text = str(query or "").strip()
    if text:
        like = f"%{text}%"
        filters.append("(p.internal_code LIKE ? OR p.product_name LIKE ? OR p.product_spec LIKE ? OR p.category LIKE ? OR p.supplier LIKE ?)")
        params.extend([like, like, like, like, like])
    if category:
        filters.append("p.category = ?")
        params.append(category)
    if status:
        if status not in VALID_LEARNING_STATUSES:
            raise ValueError(f"Invalid learning status: {status}")
        filters.append("COALESCE(ls.status, 'new') = ?")
        params.append(status)
    where = "WHERE " + " AND ".join(filters) if filters else ""
    params.append(safe_limit)
    with closing(self._connect()) as conn:
        rows = conn.execute(
            f"""
            SELECT p.*, m.period, m.opening_qty, m.in_qty, m.out_qty, m.closing_qty, m.safety_stock, m.warning,
                   COALESCE(ls.status, 'new') AS learning_state,
                   COALESCE(ls.review_count, 0) AS review_count,
                   COALESCE(ls.last_reviewed_at, '') AS last_reviewed_at,
                   COALESCE(ls.updated_at, '') AS learning_updated_at
            FROM products p
            LEFT JOIN product_movements m
              ON m.internal_code = p.internal_code
             AND m.period = (
                SELECT MAX(latest.period)
                FROM product_movements latest
                WHERE latest.internal_code = p.internal_code
             )
            LEFT JOIN learning_status ls ON ls.internal_code = p.internal_code
            {where}
            ORDER BY
              CASE COALESCE(ls.status, 'new')
                WHEN 'new' THEN 0
                WHEN 'learning' THEN 1
                WHEN 'reviewing' THEN 2
                WHEN 'mastered' THEN 3
                ELSE 4
              END,
              p.internal_code
            LIMIT ?
            """,
            params,
        ).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            item["movement"] = {
                "period": item.pop("period"),
                "opening_qty": item.pop("opening_qty"),
                "in_qty": item.pop("in_qty"),
                "out_qty": item.pop("out_qty"),
                "closing_qty": item.pop("closing_qty"),
                "safety_stock": item.pop("safety_stock"),
                "warning": item.pop("warning"),
            }
            item["learning_status"] = {
                "internal_code": item["internal_code"],
                "status": item.pop("learning_state"),
                "review_count": item.pop("review_count"),
                "last_reviewed_at": item.pop("last_reviewed_at"),
                "updated_at": item.pop("learning_updated_at"),
            }
            item["document_state"] = self._document_state_for_product(conn, item)
            result.append(item)
        return result
```

- [ ] **Step 4: Run learning status tests**

Run:

```powershell
python -m unittest tests.test_learning_status -v
```

Expected: all tests pass.

- [ ] **Step 5: Commit**

```powershell
git add material_learning/store.py tests/test_learning_status.py
git commit -m "feat: add product library read model"
```

## Task 3: API Endpoints

**Files:**
- Modify: `material_learning/app_server.py`
- Create: `tests/test_product_library_api.py`

- [ ] **Step 1: Write failing API helper tests**

Add `tests/test_product_library_api.py`:

```python
import tempfile
import unittest
from pathlib import Path

from material_learning.app_server import build_learning_summary, build_product_payload, build_products_payload
from material_learning.store import MaterialStore
from tests.test_store import PRODUCT


class ProductLibraryApiTest(unittest.TestCase):
    def test_build_products_payload_returns_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_products([PRODUCT])

            payload = build_products_payload(store, {"q": ["AUJ"]})

            self.assertEqual(payload["products"][0]["internal_code"], "AUJ2001")

    def test_build_product_payload_returns_search_shape_for_exact_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_products([PRODUCT])

            payload = build_product_payload(store, [], "AUJ2001")

            self.assertEqual(payload["product"]["internal_code"], "AUJ2001")

    def test_build_learning_summary_counts_states(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            other = dict(PRODUCT, internal_code="BUJ3001", product_name="KTS-OTHER")
            store.save_products([PRODUCT, other])
            store.set_learning_status("BUJ3001", "mastered")

            payload = build_learning_summary(store)

            self.assertEqual(payload["counts"]["new"], 1)
            self.assertEqual(payload["counts"]["mastered"], 1)
            self.assertEqual(payload["queue"][0]["internal_code"], "AUJ2001")


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
python -m unittest tests.test_product_library_api -v
```

Expected: fails because helper functions do not exist.

- [ ] **Step 3: Implement API helpers and routes**

In `material_learning/app_server.py`, add helper functions:

```python
def _first(params: dict, name: str, default: str = "") -> str:
    return params.get(name, [default])[0]

def build_products_payload(store: MaterialStore, params: dict) -> dict:
    products = store.product_rows(
        query=_first(params, "q"),
        category=_first(params, "category"),
        status=_first(params, "status"),
        limit=int(_first(params, "limit", "80") or "80"),
    )
    return {"products": products}

def build_product_payload(store: MaterialStore, cards: list[dict], code: str) -> dict:
    payload = build_search_payload(store, cards, code)
    exact = next((item for item in payload["results"] if item["internal_code"] == code), None)
    return {"product": exact, "query": code}

def build_learning_summary(store: MaterialStore) -> dict:
    rows = store.product_rows(limit=200)
    counts = {"new": 0, "learning": 0, "reviewing": 0, "mastered": 0}
    categories = {}
    for row in rows:
        state = row["learning_status"]["status"]
        counts[state] = counts.get(state, 0) + 1
        categories[row["category"]] = categories.get(row["category"], 0) + 1
    queue = [row for row in rows if row["learning_status"]["status"] != "mastered"][:8]
    return {"counts": counts, "categories": categories, "queue": queue}
```

In `MaterialLearningHandler.do_GET`, add routes before document routes:

```python
if parsed.path == "/api/products":
    return self._json(build_products_payload(self.store, parse_qs(parsed.query)))
if parsed.path == "/api/product":
    code = parse_qs(parsed.query).get("code", [""])[0]
    return self._json(build_product_payload(self.store, self.cards, code))
if parsed.path == "/api/learning-summary":
    return self._json(build_learning_summary(self.store))
if parsed.path == "/api/set-learning-status":
    params = parse_qs(parsed.query)
    code = params.get("code", [""])[0]
    status = params.get("status", [""])[0]
    try:
        learning_status = self.store.set_learning_status(code, status)
    except ValueError as error:
        return self._json({"ok": False, "error": str(error)}, status=400)
    return self._json({"ok": True, "learning_status": learning_status})
```

- [ ] **Step 4: Run API tests**

Run:

```powershell
python -m unittest tests.test_product_library_api tests.test_app_server -v
```

Expected: tests pass and existing search behavior remains stable.

- [ ] **Step 5: Commit**

```powershell
git add material_learning/app_server.py tests/test_product_library_api.py
git commit -m "feat: add product library api"
```

## Task 4: Frontend Learning Loop And Product Table

**Files:**
- Modify: `web/index.html`
- Modify: `web/app.js`
- Modify: `web/app.css`

- [ ] **Step 1: Add static hooks**

In `web/index.html`, update the progress card:

```html
<section class="progress-card" aria-label="学习完成度">
  <div class="progress-head"><strong>新人进度</strong><b id="progressPercent">0%</b></div>
  <span class="progress-track"><span id="progressFill" style="width:0%"></span></span>
  <p id="progressDetail">正在读取学习进度。</p>
  <div id="todayQueue" class="today-queue"></div>
</section>
```

Add a product library section after `resultArea`:

```html
<section id="productLibrary" class="product-library" aria-label="产品库"></section>
```

- [ ] **Step 2: Add JS renderers**

In `web/app.js`, extend `els`:

```javascript
progressPercent: document.querySelector("#progressPercent"),
progressFill: document.querySelector("#progressFill"),
progressDetail: document.querySelector("#progressDetail"),
todayQueue: document.querySelector("#todayQueue"),
productLibrary: document.querySelector("#productLibrary"),
```

Add label helpers:

```javascript
const learningLabels = {
  new: "待学习",
  learning: "学习中",
  reviewing: "复习中",
  mastered: "已掌握",
};

const documentLabels = {
  missing: "缺资料",
  needs_extraction: "待整理",
  ready: "有资料",
  customer_ready: "客户可发",
};
```

Add `loadLearningSummary()`:

```javascript
async function loadLearningSummary() {
  const response = await fetch("/api/learning-summary");
  const payload = await response.json();
  const counts = payload.counts || {};
  const total = Object.values(counts).reduce((sum, value) => sum + Number(value || 0), 0);
  const mastered = Number(counts.mastered || 0);
  const percent = total ? Math.round((mastered / total) * 100) : 0;
  els.progressPercent.textContent = `${percent}%`;
  els.progressFill.style.width = `${percent}%`;
  els.progressDetail.textContent = `待学：${counts.new || 0} 个；复习：${counts.reviewing || 0} 个；已掌握：${counts.mastered || 0} 个。`;
  els.todayQueue.innerHTML = (payload.queue || []).slice(0, 4).map((item) =>
    `<button type="button" data-product-code="${escapeHtml(item.internal_code)}">${escapeHtml(item.internal_code)}<span>${escapeHtml(item.category)}</span></button>`
  ).join("");
}
```

Add `loadProductLibrary()` and `renderProductLibrary()`:

```javascript
async function loadProductLibrary(query = "") {
  const response = await fetch(`/api/products?q=${encodeURIComponent(query)}&limit=80`);
  const payload = await response.json();
  renderProductLibrary(payload.products || []);
}

function renderProductLibrary(products) {
  if (!products.length) {
    els.productLibrary.innerHTML = `<article class="panel table-panel"><strong>产品库</strong><p>暂无产品数据。</p></article>`;
    return;
  }
  els.productLibrary.innerHTML = `
    <article class="panel table-panel">
      <div class="panel-head">
        <strong>产品库</strong>
        <span class="meta">${products.length} 项</span>
      </div>
      <div class="product-table" role="table">
        <div class="product-row product-row-head" role="row">
          <span>编码</span><span>品名</span><span>分类</span><span>供应</span><span>规格</span><span>结存</span><span>资料</span><span>学习</span>
        </div>
        ${products.map((item) => `
          <button class="product-row" type="button" data-product-code="${escapeHtml(item.internal_code)}" role="row">
            <span><b>${escapeHtml(item.internal_code)}</b></span>
            <span>${escapeHtml(item.product_name)}</span>
            <span>${escapeHtml(item.category)}</span>
            <span>${escapeHtml(item.supplier || "-")}</span>
            <span>${escapeHtml([item.pi_thickness, item.ad_thickness, item.width].filter(Boolean).join(" / ") || "-")}</span>
            <span>${escapeHtml(item.movement?.closing_qty ?? "-")}</span>
            <span><i class="state-chip doc-${escapeHtml(item.document_state)}">${escapeHtml(documentLabels[item.document_state] || item.document_state)}</i></span>
            <span><i class="state-chip learn-${escapeHtml(item.learning_status.status)}">${escapeHtml(learningLabels[item.learning_status.status] || item.learning_status.status)}</i></span>
          </button>
        `).join("")}
      </div>
    </article>`;
}
```

- [ ] **Step 3: Add exact product loading and learning status actions**

Add:

```javascript
async function loadProductByCode(code) {
  const response = await fetch(`/api/product?code=${encodeURIComponent(code)}`);
  const payload = await response.json();
  if (payload.product) {
    renderProduct(payload.product);
    setStatus("ready", "已载入产品", `${payload.product.internal_code} · ${payload.product.category}`);
  }
}

async function setLearningStatus(code, status) {
  const response = await fetch(`/api/set-learning-status?code=${encodeURIComponent(code)}&status=${encodeURIComponent(status)}`);
  const payload = await response.json();
  if (!payload.ok) {
    setStatus("error", "学习状态失败", payload.error || "状态无效");
    return;
  }
  await loadProductByCode(code);
  await loadProductLibrary(els.input.value.trim());
  await loadLearningSummary();
}
```

In `renderProductDesktop()` and mobile learning panel, add a learning status control:

```javascript
function learningControls(product) {
  const status = product.learning_status?.status || "new";
  return `
    <div class="learning-controls" data-learning-code="${escapeHtml(product.internal_code)}">
      ${["new", "learning", "reviewing", "mastered"].map((item) =>
        `<button type="button" class="${item === status ? "active" : ""}" data-learning-status="${item}">${escapeHtml(learningLabels[item])}</button>`
      ).join("")}
    </div>`;
}
```

Render `learningControls(product)` inside the learning card.

In the shared click handler, add:

```javascript
const productButton = event.target.closest("[data-product-code]");
const learningButton = event.target.closest("[data-learning-status]");
if (productButton) {
  await loadProductByCode(productButton.dataset.productCode);
}
if (learningButton) {
  const container = learningButton.closest("[data-learning-code]");
  await setLearningStatus(container.dataset.learningCode, learningButton.dataset.learningStatus);
}
```

Call initial loaders:

```javascript
loadLearningSummary();
loadProductLibrary();
```

After a normal search, call `loadProductLibrary(query)`.

- [ ] **Step 4: Add CSS for product table and learning controls**

Add to `web/app.css`:

```css
.today-queue {
  display: grid;
  gap: 6px;
  margin-top: 10px;
}

.today-queue button,
.learning-controls button {
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--surface);
  color: var(--ink);
}

.today-queue button {
  display: flex;
  justify-content: space-between;
  min-height: 30px;
  padding: 0 8px;
  font-size: 12px;
}

.product-library {
  margin-top: 12px;
}

.table-panel {
  overflow: hidden;
}

.product-table {
  display: grid;
  gap: 1px;
  overflow-x: auto;
  background: var(--border);
}

.product-row {
  display: grid;
  grid-template-columns: 92px minmax(150px, 1.2fr) 84px 76px minmax(180px, 1fr) 74px 86px 86px;
  gap: 8px;
  align-items: center;
  min-width: 920px;
  min-height: 38px;
  border: 0;
  padding: 0 12px;
  background: var(--surface);
  color: var(--ink);
  text-align: left;
  font-size: 12px;
}

.product-row:not(.product-row-head):hover {
  background: var(--accent-soft);
}

.product-row-head {
  color: var(--muted);
  font-weight: 800;
}

.state-chip {
  display: inline-flex;
  align-items: center;
  min-height: 22px;
  border-radius: 999px;
  padding: 0 8px;
  font-style: normal;
  font-weight: 800;
  font-size: 11px;
}

.doc-missing,
.doc-needs_extraction {
  background: var(--error-bg);
  color: var(--error-ink);
}

.doc-ready,
.learn-reviewing {
  background: var(--warning-bg);
  color: var(--warning-ink);
}

.doc-customer_ready,
.learn-mastered,
.learn-learning {
  background: var(--accent-soft);
  color: var(--accent-dark);
}

.learn-new {
  background: var(--surface-muted);
  color: var(--muted);
}

.learning-controls {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 12px;
}

.learning-controls button {
  min-height: 30px;
  padding: 0 10px;
}

.learning-controls .active {
  border-color: var(--accent);
  background: var(--accent);
  color: #fff;
}
```

Add inside the existing mobile media query:

```css
.product-library {
  margin-top: 10px;
}

.product-row,
.product-row-head {
  grid-template-columns: 78px minmax(130px, 1fr) 72px 70px;
  min-width: 0;
}

.product-row span:nth-child(4),
.product-row span:nth-child(5),
.product-row span:nth-child(6),
.product-row span:nth-child(7) {
  display: none;
}
```

- [ ] **Step 5: Run unit tests**

Run:

```powershell
python -m unittest discover -s tests -v
```

Expected: all tests pass.

- [ ] **Step 6: Commit**

```powershell
git add web/index.html web/app.js web/app.css
git commit -m "feat: add learning loop product library ui"
```

## Task 5: Documentation And Final Verification

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Update README**

Add a short section:

```markdown
## Learning Loop

The app keeps local learning status per internal product code. Use the product detail learning controls to mark a product as 待学习, 学习中, 复习中, or 已掌握. The product library table combines imported product data, latest movement, document state, and learning state.
```

- [ ] **Step 2: Run full verification**

Run:

```powershell
python -m unittest discover -s tests -v
Get-ChildItem -LiteralPath 'material_learning' -Filter '*.py' | ForEach-Object { python -m py_compile $_.FullName }
```

Expected: tests pass and compile emits no errors.

- [ ] **Step 3: Restart local server with real files**

Run:

```powershell
Get-CimInstance Win32_Process -Filter "name='python.exe'" |
  Where-Object { $_.CommandLine -like '*material_learning.app_server*' } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force }

python -m material_learning.app_server `
  --import-inventory "C:\Users\Administrator\Desktop\产品进出存2026年6月份.xlsx" `
  --import-product-codes "C:\Users\Administrator\Desktop\内部产品编码表-更新26.1.27.xlsx" `
  --import-documents "D:\AriFile\AriFile.rar" `
  --host 127.0.0.1 --port 8787
```

Expected: app starts at `http://127.0.0.1:8787/`.

- [ ] **Step 4: Browser smoke checks**

Use Playwright to verify:

```javascript
await page.goto("http://127.0.0.1:8787/");
await page.fill("#searchInput", "AUJ2001");
await page.click("#searchButton");
const text = await page.locator("body").innerText();
if (!text.includes("AUJ2001") || !text.includes("产品库") || !text.includes("待学习")) {
  throw new Error("desktop learning loop smoke failed");
}
```

Mobile check:

```javascript
await mobile.goto("http://127.0.0.1:8787/");
await mobile.fill("#searchInput", "AUJ2001");
await mobile.click("#searchButton");
const mobileText = await mobile.locator("body").innerText();
if (!mobileText.includes("学习") || !mobileText.includes("资料")) {
  throw new Error("mobile tabs smoke failed");
}
```

- [ ] **Step 5: Commit and push**

```powershell
git add README.md
git commit -m "docs: describe learning loop workflow"
git push origin main
```

## Self-Review

- Spec coverage: persistent learning status is in Task 1; product library rows and computed document state are in Task 2; API endpoints are in Task 3; desktop table and mobile list are in Task 4; docs and verification are in Task 5.
- Placeholder scan: no unfinished placeholders or unspecified edge handling remains.
- Type consistency: statuses are `new`, `learning`, `reviewing`, `mastered`; document states are `missing`, `needs_extraction`, `ready`, `customer_ready`; API helpers use these same strings.
