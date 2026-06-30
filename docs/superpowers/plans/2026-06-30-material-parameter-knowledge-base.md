# Material Parameter Knowledge Base Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a first-pass evidence-backed material parameter knowledge base for PI stiffener materials and Arisawa adhesive / coverlay / FCCL materials.

**Architecture:** Keep the existing product and document tables intact. Add focused knowledge tables for source documents, material profiles, material parameters, and customer-problem links; importers create source-backed seed profiles from real folders first, then add structured parameters from reliable Excel/spec cues. Extend APIs and UI so advisor results can show evidence instead of only rule text.

**Tech Stack:** Python standard library, SQLite, existing local HTTP server, existing XLSX XML reader, vanilla HTML/CSS/JS, `unittest`, Playwright/browser smoke where available.

---

## File Structure

- Create `material_learning/knowledge.py`: file classification, seed profile creation, parameter constants, Excel/text extraction helpers.
- Modify `material_learning/store.py`: schema for `source_documents`, `material_profiles`, `material_parameters`, `customer_problem_links`; save/query methods.
- Modify `material_learning/app_server.py`: import flag, knowledge endpoints, advisor evidence enrichment.
- Modify `material_learning/document_indexer.py`: support more real document extensions and readable Chinese document-type constants.
- Modify `web/index.html`: add parameter-library hooks.
- Modify `web/app.js`: fetch/render material profiles, parameter cards, comparison table, advisor evidence.
- Modify `web/app.css`: dense parameter card/table and mobile-safe layout.
- Create `tests/test_knowledge_classifier.py`: classifier and seed-profile tests.
- Create `tests/test_knowledge_store.py`: schema/save/query tests.
- Create `tests/test_knowledge_api.py`: HTTP route tests.
- Modify `README.md`: document knowledge import commands.

---

## Task 1: Knowledge Classifier And Seed Profiles

**Files:**
- Create: `material_learning/knowledge.py`
- Create: `tests/test_knowledge_classifier.py`

- [ ] **Step 1: Write failing classifier tests**

Create `tests/test_knowledge_classifier.py`:

```python
import unittest
from pathlib import Path

from material_learning.knowledge import classify_knowledge_file, build_seed_profile


class KnowledgeClassifierTest(unittest.TestCase):
    def test_classifies_okt_pi_stiffener_file(self):
        path = Path(r"D:\AriFile\奥科泰，科泰顺\1补强规格书和SGS及MSDS\OKT-PI7025（X）规格承认书.pdf")
        doc = classify_knowledge_file(path)

        self.assertEqual(doc["supplier"], "OKT/KTS")
        self.assertEqual(doc["material_family"], "PI补强 / Stiffener")
        self.assertEqual(doc["document_type"], "TDS")
        self.assertEqual(doc["status"], "indexed")

    def test_classifies_arisawa_low_dk_adhesive_file(self):
        path = Path(r"D:\AriFile\有沢资料\A26R-高频低损耗纯胶\A26R的介绍_191010 .pdf")
        doc = classify_knowledge_file(path)

        self.assertEqual(doc["supplier"], "有沢 / Arisawa")
        self.assertEqual(doc["material_family"], "纯胶 / Bonding Sheet")
        self.assertEqual(doc["document_type"], "INTRO")

    def test_seed_profile_keeps_source_and_review_status(self):
        doc = classify_knowledge_file(Path(r"D:\AriFile\有沢资料\LOW DK 纯胶膜使用说明书--A23F.pdf"))
        profile = build_seed_profile(doc)

        self.assertEqual(profile["supplier"], "有沢 / Arisawa")
        self.assertEqual(profile["material_family"], "纯胶 / Bonding Sheet")
        self.assertIn("A23F", profile["material_name"])
        self.assertEqual(profile["review_status"], "unreviewed")


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```powershell
python -m unittest tests.test_knowledge_classifier -v
```

Expected: `ModuleNotFoundError: No module named 'material_learning.knowledge'`.

- [ ] **Step 3: Implement classifier module**

Create `material_learning/knowledge.py`:

```python
from __future__ import annotations

from pathlib import Path
import re


SUPPORTED_KNOWLEDGE_EXTENSIONS = {
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    ".jpg", ".jpeg", ".png", ".tif", ".tiff", ".zip", ".rar",
}

PARAMETER_LABELS = {
    "pi_thickness": "PI厚度",
    "adhesive_thickness": "胶厚",
    "total_thickness": "总厚度",
    "hardness": "硬度",
    "elastic_modulus": "弹性模量",
    "tensile_strength": "拉伸强度",
    "elongation": "断裂伸长率",
    "density": "密度",
    "storage_condition": "保存条件",
    "shelf_life": "保质期",
    "overflow": "溢胶量",
    "peel_strength": "剥离强度",
    "tg": "Tg",
    "cte": "CTE",
    "low_dk": "Low DK",
    "ion_migration": "耐离子迁移",
    "press_condition": "压合条件",
}


def _compact(text: str) -> str:
    return re.sub(r"\s+", "", str(text or "")).lower()


def _document_type(name: str) -> str:
    text = _compact(name)
    if any(key in text for key in ["规格", "承认书", "tds", "datasheet"]):
        return "TDS"
    if any(key in text for key in ["msds", "sds", "安全"]):
        return "MSDS"
    if any(key in text for key in ["sgs", "rohs", "卤素", "halogen", "pfos", "tsca", "cti", "iatf", "16949"]):
        return "CERT"
    if any(key in text for key in ["介绍", "使用说明", "命名规则", "彩页"]):
        return "INTRO"
    if any(key in text for key in ["性能", "弹性模量", "硬度", "溢胶", "剥离", "tg", "cte", "离子迁移"]):
        return "TEST_DATA"
    if Path(name).suffix.lower() in {".zip", ".rar"}:
        return "ARCHIVE"
    return "OTHER"


def _supplier(path: Path) -> str:
    text = str(path)
    compact = _compact(text)
    if "有沢" in text or "arisawa" in compact:
        return "有沢 / Arisawa"
    if any(key in text for key in ["奥科泰", "科泰顺"]) or any(key in compact for key in ["okt", "kts"]):
        return "OKT/KTS"
    if "宇部" in text or "ube" in compact:
        return "宇部 / UBE"
    if "skc" in compact:
        return "SKC"
    return "未识别"


def _family(path: Path) -> str:
    text = str(path)
    compact = _compact(text)
    if any(key in text for key in ["补强", "硬度", "弹性模量"]) or any(key in compact for key in ["stiffener", "pi7025", "pi8025"]):
        return "PI补强 / Stiffener"
    if any(key in text for key in ["纯胶", "胶膜"]) or any(key in compact for key in ["bonding", "bondply", "adhesive", "a26r", "a23f"]):
        return "纯胶 / Bonding Sheet"
    if any(key in text for key in ["覆盖膜", "感光覆盖膜"]) or any(key in compact for key in ["coverlay", "cvl"]):
        return "覆盖膜 / Coverlay"
    if any(key in text for key in ["基材", "铜箔"]) or "fccl" in compact:
        return "FCCL / 基材"
    return "待判断"


def classify_knowledge_file(path: Path | str) -> dict:
    file_path = Path(path)
    return {
        "file_path": str(file_path),
        "file_name": file_path.name,
        "supplier": _supplier(file_path),
        "material_family": _family(file_path),
        "document_type": _document_type(file_path.name),
        "status": "needs_extraction" if file_path.suffix.lower() in {".zip", ".rar"} else "indexed",
    }


def material_name_from_file(file_name: str) -> str:
    stem = Path(file_name).stem
    match = re.search(r"(OKT-PI[0-9A-Za-z（）()\-]+|A[0-9]{2}[A-Z]?|AE[0-9]{2}|[A-Z]{2,}[0-9]{2,})", stem, re.I)
    return match.group(1).strip() if match else stem.strip()


def build_seed_profile(document: dict) -> dict:
    return {
        "supplier": document["supplier"],
        "material_family": document["material_family"],
        "material_name": material_name_from_file(document["file_name"]),
        "series": "",
        "application_summary": "",
        "source_paths": [document["file_path"]],
        "review_status": "unreviewed",
    }
```

- [ ] **Step 4: Run classifier tests**

Run:

```powershell
python -m unittest tests.test_knowledge_classifier -v
```

Expected: 3 tests pass.

- [ ] **Step 5: Commit**

```powershell
git add material_learning\knowledge.py tests\test_knowledge_classifier.py
git commit -m "feat: add material knowledge classifier"
```

---

## Task 2: Knowledge Store Schema And Queries

**Files:**
- Modify: `material_learning/store.py`
- Create: `tests/test_knowledge_store.py`

- [ ] **Step 1: Write failing store tests**

Create `tests/test_knowledge_store.py`:

```python
import tempfile
import unittest
from pathlib import Path

from material_learning.store import MaterialStore


SOURCE_DOC = {
    "file_path": r"D:\AriFile\有沢资料\LOW DK 纯胶膜使用说明书--A23F.pdf",
    "file_name": "LOW DK 纯胶膜使用说明书--A23F.pdf",
    "supplier": "有沢 / Arisawa",
    "material_family": "纯胶 / Bonding Sheet",
    "document_type": "INTRO",
    "status": "indexed",
}


class KnowledgeStoreTest(unittest.TestCase):
    def test_save_source_documents_and_profiles(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "db.sqlite")
            store.ensure_schema()

            store.save_source_documents([SOURCE_DOC])
            docs = store.source_documents_for_query("A23F")
            self.assertEqual(len(docs), 1)
            self.assertEqual(docs[0]["supplier"], "有沢 / Arisawa")

            profile = {
                "supplier": "有沢 / Arisawa",
                "material_family": "纯胶 / Bonding Sheet",
                "material_name": "A23F",
                "series": "A23F",
                "application_summary": "",
                "source_paths": [SOURCE_DOC["file_path"]],
                "review_status": "unreviewed",
            }
            store.save_material_profiles([profile])
            profiles = store.material_profiles(query="A23F")
            self.assertEqual(profiles[0]["material_name"], "A23F")
            self.assertEqual(profiles[0]["parameter_summary"]["known"], 0)

    def test_save_parameters_with_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "db.sqlite")
            store.ensure_schema()
            store.save_source_documents([SOURCE_DOC])
            store.save_material_profiles([{
                "supplier": "有沢 / Arisawa",
                "material_family": "纯胶 / Bonding Sheet",
                "material_name": "A23F",
                "series": "A23F",
                "application_summary": "",
                "source_paths": [SOURCE_DOC["file_path"]],
                "review_status": "unreviewed",
            }])
            profile = store.material_profiles(query="A23F")[0]

            store.save_material_parameters([{
                "profile_id": profile["profile_id"],
                "parameter_key": "tg",
                "label_zh": "Tg",
                "value": "待补充",
                "unit": "",
                "condition": "",
                "source_path": SOURCE_DOC["file_path"],
                "source_locator": "file name",
                "confidence": "low",
                "review_status": "unreviewed",
            }])
            detail = store.material_profile(profile["profile_id"])
            self.assertEqual(detail["parameters"][0]["source_file"], SOURCE_DOC["file_name"])
            self.assertEqual(detail["parameters"][0]["value"], "待补充")


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run tests to verify failure**

```powershell
python -m unittest tests.test_knowledge_store -v
```

Expected: fails because store methods do not exist.

- [ ] **Step 3: Add schema**

Modify `MaterialStore.ensure_schema()` by adding these tables inside the `executescript` block:

```sql
CREATE TABLE IF NOT EXISTS source_documents (
    document_id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_path TEXT NOT NULL UNIQUE,
    file_name TEXT NOT NULL,
    supplier TEXT NOT NULL,
    material_family TEXT NOT NULL,
    document_type TEXT NOT NULL,
    status TEXT NOT NULL,
    indexed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS material_profiles (
    profile_id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier TEXT NOT NULL,
    material_family TEXT NOT NULL,
    material_name TEXT NOT NULL,
    series TEXT NOT NULL,
    application_summary TEXT NOT NULL,
    review_status TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(supplier, material_family, material_name)
);

CREATE TABLE IF NOT EXISTS profile_source_documents (
    profile_id INTEGER NOT NULL,
    document_id INTEGER NOT NULL,
    PRIMARY KEY (profile_id, document_id)
);

CREATE TABLE IF NOT EXISTS material_parameters (
    parameter_id INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id INTEGER NOT NULL,
    parameter_key TEXT NOT NULL,
    label_zh TEXT NOT NULL,
    value TEXT NOT NULL,
    unit TEXT NOT NULL,
    condition TEXT NOT NULL,
    source_document_id INTEGER NOT NULL,
    source_locator TEXT NOT NULL,
    confidence TEXT NOT NULL,
    review_status TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(profile_id, parameter_key, condition, source_document_id)
);

CREATE TABLE IF NOT EXISTS customer_problem_links (
    problem_key TEXT PRIMARY KEY,
    problem_label TEXT NOT NULL,
    material_family TEXT NOT NULL,
    parameter_keys TEXT NOT NULL,
    questions_to_ask TEXT NOT NULL,
    risk_notes TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_source_documents_name ON source_documents(file_name);
CREATE INDEX IF NOT EXISTS idx_material_profiles_family ON material_profiles(material_family);
CREATE INDEX IF NOT EXISTS idx_material_parameters_key ON material_parameters(parameter_key);
```

- [ ] **Step 4: Add store methods**

Add methods to `MaterialStore`:

```python
    def save_source_documents(self, documents: list[dict]) -> None:
        with closing(self._connect()) as conn:
            conn.executemany(
                """
                INSERT INTO source_documents (
                    file_path, file_name, supplier, material_family, document_type, status, indexed_at
                ) VALUES (
                    :file_path, :file_name, :supplier, :material_family, :document_type, :status, datetime('now')
                )
                ON CONFLICT(file_path) DO UPDATE SET
                    file_name=excluded.file_name,
                    supplier=excluded.supplier,
                    material_family=excluded.material_family,
                    document_type=excluded.document_type,
                    status=excluded.status,
                    indexed_at=excluded.indexed_at
                """,
                documents,
            )
            conn.commit()

    def source_documents_for_query(self, query: str = "", limit: int = 50) -> list[dict]:
        text = str(query or "").strip()
        like = f"%{text}%"
        with closing(self._connect()) as conn:
            rows = conn.execute(
                """
                SELECT document_id, file_path, file_name, supplier, material_family, document_type, status, indexed_at
                FROM source_documents
                WHERE ? = '' OR file_name LIKE ? OR supplier LIKE ? OR material_family LIKE ? OR document_type LIKE ?
                ORDER BY supplier, material_family, file_name
                LIMIT ?
                """,
                (text, like, like, like, like, int(limit)),
            ).fetchall()
        return [dict(row) for row in rows]

    def _source_document_id(self, conn: sqlite3.Connection, file_path: str) -> int | None:
        row = conn.execute("SELECT document_id FROM source_documents WHERE file_path = ?", (file_path,)).fetchone()
        return int(row["document_id"]) if row else None

    def save_material_profiles(self, profiles: list[dict]) -> None:
        with closing(self._connect()) as conn:
            for profile in profiles:
                conn.execute(
                    """
                    INSERT INTO material_profiles (
                        supplier, material_family, material_name, series, application_summary, review_status, updated_at
                    ) VALUES (
                        :supplier, :material_family, :material_name, :series, :application_summary, :review_status, datetime('now')
                    )
                    ON CONFLICT(supplier, material_family, material_name) DO UPDATE SET
                        series=excluded.series,
                        application_summary=excluded.application_summary,
                        review_status=excluded.review_status,
                        updated_at=excluded.updated_at
                    """,
                    profile,
                )
                row = conn.execute(
                    """
                    SELECT profile_id FROM material_profiles
                    WHERE supplier = ? AND material_family = ? AND material_name = ?
                    """,
                    (profile["supplier"], profile["material_family"], profile["material_name"]),
                ).fetchone()
                if not row:
                    continue
                profile_id = int(row["profile_id"])
                for path in profile.get("source_paths", []):
                    document_id = self._source_document_id(conn, path)
                    if document_id:
                        conn.execute(
                            """
                            INSERT OR IGNORE INTO profile_source_documents (profile_id, document_id)
                            VALUES (?, ?)
                            """,
                            (profile_id, document_id),
                        )
            conn.commit()

    def material_profiles(self, query: str = "", family: str = "", supplier: str = "", limit: int = 80) -> list[dict]:
        filters = []
        params: list[str | int] = []
        text = str(query or "").strip()
        if text:
            like = f"%{text}%"
            filters.append("(mp.material_name LIKE ? OR mp.series LIKE ? OR mp.application_summary LIKE ?)")
            params.extend([like, like, like])
        if family:
            filters.append("mp.material_family = ?")
            params.append(family)
        if supplier:
            filters.append("mp.supplier = ?")
            params.append(supplier)
        where = "WHERE " + " AND ".join(filters) if filters else ""
        params.append(max(1, min(int(limit or 80), 200)))
        with closing(self._connect()) as conn:
            rows = conn.execute(
                f"""
                SELECT mp.*,
                       COUNT(DISTINCT p.parameter_id) AS parameter_count,
                       SUM(CASE WHEN p.value != '待补充' THEN 1 ELSE 0 END) AS known_count
                FROM material_profiles mp
                LEFT JOIN material_parameters p ON p.profile_id = mp.profile_id
                {where}
                GROUP BY mp.profile_id
                ORDER BY mp.supplier, mp.material_family, mp.material_name
                LIMIT ?
                """,
                params,
            ).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            item["parameter_summary"] = {
                "total": int(item.pop("parameter_count") or 0),
                "known": int(item.pop("known_count") or 0),
            }
            result.append(item)
        return result

    def save_material_parameters(self, parameters: list[dict]) -> None:
        with closing(self._connect()) as conn:
            rows = []
            for parameter in parameters:
                source_document_id = self._source_document_id(conn, parameter["source_path"])
                if not source_document_id:
                    continue
                item = dict(parameter)
                item["source_document_id"] = source_document_id
                rows.append(item)
            conn.executemany(
                """
                INSERT INTO material_parameters (
                    profile_id, parameter_key, label_zh, value, unit, condition,
                    source_document_id, source_locator, confidence, review_status, updated_at
                ) VALUES (
                    :profile_id, :parameter_key, :label_zh, :value, :unit, :condition,
                    :source_document_id, :source_locator, :confidence, :review_status, datetime('now')
                )
                ON CONFLICT(profile_id, parameter_key, condition, source_document_id) DO UPDATE SET
                    label_zh=excluded.label_zh,
                    value=excluded.value,
                    unit=excluded.unit,
                    source_locator=excluded.source_locator,
                    confidence=excluded.confidence,
                    review_status=excluded.review_status,
                    updated_at=excluded.updated_at
                """,
                rows,
            )
            conn.commit()

    def material_profile(self, profile_id: int) -> dict | None:
        with closing(self._connect()) as conn:
            profile = conn.execute(
                """
                SELECT profile_id, supplier, material_family, material_name, series,
                       application_summary, review_status, updated_at
                FROM material_profiles
                WHERE profile_id = ?
                """,
                (int(profile_id),),
            ).fetchone()
            if not profile:
                return None
            parameters = conn.execute(
                """
                SELECT p.parameter_id, p.parameter_key, p.label_zh, p.value, p.unit, p.condition,
                       p.source_locator, p.confidence, p.review_status,
                       d.file_name AS source_file, d.file_path AS source_path
                FROM material_parameters p
                JOIN source_documents d ON d.document_id = p.source_document_id
                WHERE p.profile_id = ?
                ORDER BY p.parameter_key, p.condition
                """,
                (int(profile_id),),
            ).fetchall()
            documents = conn.execute(
                """
                SELECT d.document_id, d.file_path, d.file_name, d.supplier, d.material_family, d.document_type, d.status
                FROM profile_source_documents psd
                JOIN source_documents d ON d.document_id = psd.document_id
                WHERE psd.profile_id = ?
                ORDER BY d.document_type, d.file_name
                """,
                (int(profile_id),),
            ).fetchall()
        item = dict(profile)
        item["parameters"] = [dict(row) for row in parameters]
        item["source_documents"] = [dict(row) for row in documents]
        return item
```

- [ ] **Step 5: Run store tests**

```powershell
python -m unittest tests.test_knowledge_store -v
```

Expected: 2 tests pass.

- [ ] **Step 6: Commit**

```powershell
git add material_learning\store.py tests\test_knowledge_store.py
git commit -m "feat: add material knowledge store"
```

---

## Task 3: Knowledge Importer For Real Folders

**Files:**
- Modify: `material_learning/knowledge.py`
- Modify: `material_learning/document_indexer.py`
- Modify: `material_learning/app_server.py`
- Create: `tests/test_knowledge_api.py`

- [ ] **Step 1: Add failing importer/API tests**

Create `tests/test_knowledge_api.py`:

```python
import json
import tempfile
import unittest
from pathlib import Path

from material_learning.app_server import build_material_profiles_payload
from material_learning.knowledge import import_knowledge_documents
from material_learning.store import MaterialStore


class KnowledgeApiTest(unittest.TestCase):
    def test_import_knowledge_documents_creates_seed_profiles(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            file_path = root / "有沢资料" / "LOW DK 纯胶膜使用说明书--A23F.pdf"
            file_path.parent.mkdir()
            file_path.write_text("dummy", encoding="utf-8")

            result = import_knowledge_documents(root)

            self.assertEqual(len(result["documents"]), 1)
            self.assertEqual(result["profiles"][0]["material_family"], "纯胶 / Bonding Sheet")

    def test_material_profiles_payload_filters_family(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "db.sqlite")
            store.ensure_schema()
            doc = {
                "file_path": r"D:\AriFile\有沢资料\LOW DK 纯胶膜使用说明书--A23F.pdf",
                "file_name": "LOW DK 纯胶膜使用说明书--A23F.pdf",
                "supplier": "有沢 / Arisawa",
                "material_family": "纯胶 / Bonding Sheet",
                "document_type": "INTRO",
                "status": "indexed",
            }
            store.save_source_documents([doc])
            store.save_material_profiles([{
                "supplier": "有沢 / Arisawa",
                "material_family": "纯胶 / Bonding Sheet",
                "material_name": "A23F",
                "series": "A23F",
                "application_summary": "",
                "source_paths": [doc["file_path"]],
                "review_status": "unreviewed",
            }])

            payload = build_material_profiles_payload(store, {"family": ["纯胶 / Bonding Sheet"]})

            self.assertEqual(payload["profiles"][0]["material_name"], "A23F")


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run tests to verify failure**

```powershell
python -m unittest tests.test_knowledge_api -v
```

Expected: fails because `import_knowledge_documents` and `build_material_profiles_payload` do not exist.

- [ ] **Step 3: Extend document extensions**

In `material_learning/document_indexer.py`, update `SUPPORTED_EXTENSIONS`:

```python
SUPPORTED_EXTENSIONS = {
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    ".jpg", ".jpeg", ".png", ".tif", ".tiff", ".zip", ".rar",
}
```

Also replace mojibake constants with readable Chinese:

```python
DOCUMENT_TYPES = [
    ("MSDS", ["msds", "安全资料", "安全数据", "sds"]),
    ("SGS", ["sgs"]),
    ("TSCA", ["tsca"]),
    ("PFOS", ["pfos"]),
    ("CTI", ["cti"]),
    ("IATF", ["iatf", "16949"]),
]
```

- [ ] **Step 4: Add importer function**

Append to `material_learning/knowledge.py`:

```python
def import_knowledge_documents(root: Path | str) -> dict:
    base = Path(root)
    files = [base] if base.is_file() else sorted(path for path in base.rglob("*") if path.is_file())
    documents = []
    profiles_by_key = {}
    for path in files:
        if path.name.lower() == "thumbs.db":
            continue
        if path.suffix.lower() not in SUPPORTED_KNOWLEDGE_EXTENSIONS:
            continue
        document = classify_knowledge_file(path)
        documents.append(document)
        if document["material_family"] == "待判断":
            continue
        profile = build_seed_profile(document)
        key = (profile["supplier"], profile["material_family"], profile["material_name"])
        existing = profiles_by_key.get(key)
        if existing:
            existing["source_paths"].extend(profile["source_paths"])
        else:
            profiles_by_key[key] = profile
    return {
        "documents": documents,
        "profiles": list(profiles_by_key.values()),
        "parameters": [],
    }
```

- [ ] **Step 5: Add API payloads and CLI flag**

Modify `material_learning/app_server.py` imports:

```python
from .knowledge import import_knowledge_documents
```

Add helper:

```python
def build_material_profiles_payload(store: MaterialStore, params: dict) -> dict:
    return {
        "profiles": store.material_profiles(
            query=(params.get("q") or [""])[0],
            family=(params.get("family") or [""])[0],
            supplier=(params.get("supplier") or [""])[0],
            limit=int((params.get("limit") or ["80"])[0] or 80),
        )
    }
```

Add route before fallback:

```python
        if parsed.path == "/api/material-profiles":
            try:
                return self._json(build_material_profiles_payload(self.store, parse_qs(parsed.query)))
            except ValueError as exc:
                return self._json({"error": str(exc)}, status=400)
```

Add CLI argument:

```python
    parser.add_argument("--import-knowledge-documents", action="append", type=Path, default=[])
```

After normal document import:

```python
    for knowledge_path in args.import_knowledge_documents:
        imported = import_knowledge_documents(knowledge_path)
        store.save_source_documents(imported["documents"])
        store.save_material_profiles(imported["profiles"])
        if imported["parameters"]:
            store.save_material_parameters(imported["parameters"])
        print(
            f"Imported {len(imported['documents'])} knowledge documents "
            f"and {len(imported['profiles'])} material profiles from {knowledge_path}"
        )
```

- [ ] **Step 6: Run importer/API tests**

```powershell
python -m unittest tests.test_knowledge_classifier tests.test_knowledge_store tests.test_knowledge_api -v
```

Expected: all knowledge tests pass.

- [ ] **Step 7: Smoke import real folders**

Run:

```powershell
python -m material_learning.app_server `
  --import-knowledge-documents "D:\AriFile\有沢资料" `
  --import-knowledge-documents "D:\AriFile\奥科泰，科泰顺" `
  --host 127.0.0.1 --port 8790
```

Expected console output includes non-zero knowledge document and profile counts. Stop the process after checking output.

- [ ] **Step 8: Commit**

```powershell
git add material_learning\knowledge.py material_learning\document_indexer.py material_learning\app_server.py tests\test_knowledge_api.py
git commit -m "feat: import material knowledge documents"
```

---

## Task 4: First Structured Parameter Extraction

**Files:**
- Modify: `material_learning/knowledge.py`
- Create: `tests/test_knowledge_parameters.py`

- [ ] **Step 1: Write failing extraction tests**

Create `tests/test_knowledge_parameters.py`:

```python
import unittest

from material_learning.knowledge import extract_parameters_from_text, missing_parameter_rows


class KnowledgeParameterTest(unittest.TestCase):
    def test_extracts_pi_stiffener_mechanical_values_from_text(self):
        text = "OKT-PI7025 elastic modulus 3.5 GPa tensile strength 180 MPa elongation 45 %"
        rows = extract_parameters_from_text(
            profile_id=7,
            source_path=r"D:\AriFile\奥科泰，科泰顺\OKT-PI7025.xlsx",
            material_family="PI补强 / Stiffener",
            text=text,
            source_locator="Sheet1",
        )
        by_key = {row["parameter_key"]: row for row in rows}

        self.assertEqual(by_key["elastic_modulus"]["value"], "3.5")
        self.assertEqual(by_key["elastic_modulus"]["unit"], "GPa")
        self.assertEqual(by_key["tensile_strength"]["unit"], "MPa")
        self.assertEqual(by_key["elongation"]["unit"], "%")

    def test_extracts_arisawa_thermal_and_process_values_from_text(self):
        text = "A23F Tg 180 C CTE 30 ppm/C peel strength 1.2 N/mm resin flow 0.15 mm"
        rows = extract_parameters_from_text(
            profile_id=9,
            source_path=r"D:\AriFile\有沢资料\LOW DK 纯胶膜使用说明书--A23F.pdf",
            material_family="纯胶 / Bonding Sheet",
            text=text,
            source_locator="text",
        )
        by_key = {row["parameter_key"]: row for row in rows}

        self.assertEqual(by_key["tg"]["value"], "180")
        self.assertEqual(by_key["cte"]["unit"], "ppm/C")
        self.assertEqual(by_key["peel_strength"]["unit"], "N/mm")
        self.assertEqual(by_key["overflow"]["value"], "0.15")

    def test_missing_rows_are_visible(self):
        rows = missing_parameter_rows(
            profile_id=3,
            source_path=r"D:\AriFile\有沢资料\A23F.pdf",
            material_family="纯胶 / Bonding Sheet",
            existing_keys={"tg"},
        )
        by_key = {row["parameter_key"]: row for row in rows}

        self.assertEqual(by_key["cte"]["value"], "待补充")
        self.assertEqual(by_key["cte"]["confidence"], "low")


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run tests to verify failure**

```powershell
python -m unittest tests.test_knowledge_parameters -v
```

Expected: import errors for missing functions.

- [ ] **Step 3: Add extraction helpers**

Append to `material_learning/knowledge.py`:

```python
FAMILY_PARAMETER_KEYS = {
    "PI补强 / Stiffener": [
        "pi_thickness", "adhesive_thickness", "hardness", "elastic_modulus",
        "tensile_strength", "elongation", "density", "storage_condition", "shelf_life",
    ],
    "纯胶 / Bonding Sheet": [
        "overflow", "peel_strength", "tg", "cte", "low_dk", "ion_migration", "press_condition",
    ],
    "覆盖膜 / Coverlay": [
        "overflow", "peel_strength", "tg", "cte", "press_condition",
    ],
    "FCCL / 基材": [
        "peel_strength", "tg", "cte", "low_dk",
    ],
}

PARAMETER_PATTERNS = {
    "elastic_modulus": r"(?:elastic modulus|弹性模量)\\s*[:：]?\\s*([0-9.]+)\\s*(gpa|mpa)",
    "tensile_strength": r"(?:tensile strength|拉伸强度)\\s*[:：]?\\s*([0-9.]+)\\s*(mpa)",
    "elongation": r"(?:elongation|断裂伸长率)\\s*[:：]?\\s*([0-9.]+)\\s*(%)",
    "tg": r"(?:tg|玻璃化温度)\\s*[:：]?\\s*([0-9.]+)\\s*(?:°?c|℃|c)",
    "cte": r"(?:cte|热膨胀系数)\\s*[:：]?\\s*([0-9.]+)\\s*(ppm/°?c|ppm/c)",
    "peel_strength": r"(?:peel strength|剥离强度)\\s*[:：]?\\s*([0-9.]+)\\s*(n/mm|kgf/cm)",
    "overflow": r"(?:resin flow|overflow|溢胶(?:量)?)\\s*[:：]?\\s*([0-9.]+)\\s*(mm|um|μm)",
}


def _parameter_row(profile_id: int, source_path: str, source_locator: str, key: str, value: str, unit: str, confidence: str) -> dict:
    return {
        "profile_id": int(profile_id),
        "parameter_key": key,
        "label_zh": PARAMETER_LABELS.get(key, key),
        "value": value,
        "unit": unit,
        "condition": "",
        "source_path": source_path,
        "source_locator": source_locator,
        "confidence": confidence,
        "review_status": "unreviewed",
    }


def extract_parameters_from_text(profile_id: int, source_path: str, material_family: str, text: str, source_locator: str) -> list[dict]:
    rows = []
    for key, pattern in PARAMETER_PATTERNS.items():
        match = re.search(pattern, str(text or ""), re.I)
        if not match:
            continue
        value = match.group(1)
        unit = match.group(2).replace("°", "").upper() if key in {"tg", "cte"} else match.group(2)
        if key == "tg":
            unit = "C"
        rows.append(_parameter_row(profile_id, source_path, source_locator, key, value, unit, "medium"))
    return rows


def missing_parameter_rows(profile_id: int, source_path: str, material_family: str, existing_keys: set[str]) -> list[dict]:
    rows = []
    for key in FAMILY_PARAMETER_KEYS.get(material_family, []):
        if key in existing_keys:
            continue
        rows.append(_parameter_row(profile_id, source_path, "missing", key, "待补充", "", "low"))
    return rows
```

- [ ] **Step 4: Run parameter tests**

```powershell
python -m unittest tests.test_knowledge_parameters -v
```

Expected: 3 tests pass.

- [ ] **Step 5: Add missing-row seeding helper**

Append to `material_learning/knowledge.py`:

```python
def seed_missing_parameters_for_profile(profile: dict, source_path: str) -> list[dict]:
    existing_keys = {item["parameter_key"] for item in profile.get("parameters", [])}
    return missing_parameter_rows(
        profile_id=int(profile["profile_id"]),
        source_path=source_path,
        material_family=profile["material_family"],
        existing_keys=existing_keys,
    )
```

This helper makes `待补充` rows a first-class part of V1, so the UI can show missing Tg, CTE, peel strength, overflow, modulus, or hardness instead of hiding unknown fields.

- [ ] **Step 6: Commit**

```powershell
git add material_learning\knowledge.py tests\test_knowledge_parameters.py
git commit -m "feat: extract first material parameters"
```

---

## Task 5: Parameter API And Advisor Evidence

**Files:**
- Modify: `material_learning/store.py`
- Modify: `material_learning/app_server.py`
- Modify: `material_learning/advisor.py`
- Modify: `material_learning/knowledge.py`
- Modify: `tests/test_knowledge_api.py`
- Modify: `tests/test_advisor_api.py`

- [ ] **Step 1: Add failing API tests**

Add to `tests/test_knowledge_api.py`:

```python
from material_learning.app_server import (
    build_material_profile_payload,
    build_material_profiles_payload,
    seed_missing_parameters_for_store,
)

    def test_material_profile_route_returns_parameters(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "db.sqlite")
            store.ensure_schema()
            doc = {
                "file_path": r"D:\AriFile\有沢资料\LOW DK 纯胶膜使用说明书--A23F.pdf",
                "file_name": "LOW DK 纯胶膜使用说明书--A23F.pdf",
                "supplier": "有沢 / Arisawa",
                "material_family": "纯胶 / Bonding Sheet",
                "document_type": "INTRO",
                "status": "indexed",
            }
            store.save_source_documents([doc])
            store.save_material_profiles([{
                "supplier": "有沢 / Arisawa",
                "material_family": "纯胶 / Bonding Sheet",
                "material_name": "A23F",
                "series": "A23F",
                "application_summary": "",
                "source_paths": [doc["file_path"]],
                "review_status": "unreviewed",
            }])
            profile = store.material_profiles(query="A23F")[0]
            store.save_material_parameters([{
                "profile_id": profile["profile_id"],
                "parameter_key": "tg",
                "label_zh": "Tg",
                "value": "待补充",
                "unit": "",
                "condition": "",
                "source_path": doc["file_path"],
                "source_locator": "missing",
                "confidence": "low",
                "review_status": "unreviewed",
            }])

            seed_missing_parameters_for_store(store, [profile])
            payload = build_material_profile_payload(store, {"id": [str(profile["profile_id"])]})

            keys = {item["parameter_key"] for item in payload["profile"]["parameters"]}
            self.assertIn("tg", keys)
            self.assertIn("cte", keys)
```

Add to `tests/test_advisor_api.py`:

```python
    def test_advice_payload_includes_evidence_when_profiles_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "db.sqlite")
            store.ensure_schema()
            doc = {
                "file_path": r"D:\AriFile\奥科泰，科泰顺\OKT-PI7025.pdf",
                "file_name": "OKT-PI7025.pdf",
                "supplier": "OKT/KTS",
                "material_family": "PI补强 / Stiffener",
                "document_type": "TDS",
                "status": "indexed",
            }
            store.save_source_documents([doc])
            store.save_material_profiles([{
                "supplier": "OKT/KTS",
                "material_family": "PI补强 / Stiffener",
                "material_name": "OKT-PI7025",
                "series": "OKT-PI",
                "application_summary": "",
                "source_paths": [doc["file_path"]],
                "review_status": "unreviewed",
            }])

            payload = build_advice_payload("客户说补强脱落", store=store)

            self.assertEqual(payload["advice"]["evidence_profiles"][0]["material_name"], "OKT-PI7025")
```

- [ ] **Step 2: Run tests to verify failure**

```powershell
python -m unittest tests.test_knowledge_api tests.test_advisor_api -v
```

Expected: fails for missing `build_material_profile_payload`, `seed_missing_parameters_for_store`, and `build_advice_payload` signature/evidence.

- [ ] **Step 3: Add missing-parameter seeding**

In `material_learning/app_server.py`, import:

```python
from .knowledge import import_knowledge_documents, seed_missing_parameters_for_profile
```

Add helper:

```python
def seed_missing_parameters_for_store(store: MaterialStore, profiles: list[dict]) -> None:
    rows = []
    for profile in profiles:
        detail = store.material_profile(int(profile["profile_id"]))
        if not detail or not detail.get("source_documents"):
            continue
        source_path = detail["source_documents"][0]["file_path"]
        rows.extend(seed_missing_parameters_for_profile(detail, source_path))
    if rows:
        store.save_material_parameters(rows)
```

Update the knowledge import loop after `store.save_material_profiles(imported["profiles"])`:

```python
        saved_profiles = []
        for profile in imported["profiles"]:
            matches = store.material_profiles(
                query=profile["material_name"],
                family=profile["material_family"],
                supplier=profile["supplier"],
                limit=5,
            )
            saved_profiles.extend(matches)
        seed_missing_parameters_for_store(store, saved_profiles)
```

- [ ] **Step 4: Add profile payload helper and route**

In `material_learning/app_server.py`, add:

```python
def build_material_profile_payload(store: MaterialStore, params: dict) -> dict:
    profile_id = int((params.get("id") or ["0"])[0] or 0)
    profile = store.material_profile(profile_id)
    if not profile:
        raise ValueError("Material profile not found")
    return {"profile": profile}
```

Add route:

```python
        if parsed.path == "/api/material-profile":
            try:
                return self._json(build_material_profile_payload(self.store, parse_qs(parsed.query)))
            except ValueError as exc:
                return self._json({"error": str(exc)}, status=404)
```

- [ ] **Step 5: Enrich advice payload with evidence**

Change `build_advice_payload` signature in `app_server.py`:

```python
def build_advice_payload(query: str, store: MaterialStore | None = None) -> dict:
    advice = advise_material(query)
    if store and advice.get("primary_family") and advice["primary_family"] != "待判断":
        profiles = store.material_profiles(family=advice["primary_family"], limit=5)
        advice["evidence_profiles"] = profiles
        advice["missing_parameters"] = _missing_parameters_for_advice(advice)
    else:
        advice["evidence_profiles"] = []
        advice["missing_parameters"] = []
    return {"advice": advice}
```

Add helper:

```python
def _missing_parameters_for_advice(advice: dict) -> list[str]:
    family = advice.get("primary_family", "")
    if family == "PI补强 / Stiffener":
        return ["剥离强度", "胶厚", "压合条件", "弹性模量"]
    if family == "纯胶 / Bonding Sheet":
        return ["Tg", "CTE", "剥离强度", "溢胶量", "压合条件"]
    if family == "覆盖膜 / Coverlay":
        return ["溢胶量", "剥离强度", "开窗条件", "压合条件"]
    if family == "FCCL / 基材":
        return ["CTE", "剥离强度", "铜箔类型", "动态弯折条件"]
    return []
```

Update route call:

```python
return self._json(build_advice_payload(query, store=self.store))
```

- [ ] **Step 6: Run API tests**

```powershell
python -m unittest tests.test_knowledge_api tests.test_advisor_api -v
```

Expected: all tests pass.

- [ ] **Step 7: Commit**

```powershell
git add material_learning\app_server.py tests\test_knowledge_api.py tests\test_advisor_api.py
git commit -m "feat: expose material knowledge api"
```

---

## Task 6: Parameter Library UI

**Files:**
- Modify: `web/index.html`
- Modify: `web/app.js`
- Modify: `web/app.css`

- [ ] **Step 1: Add HTML hooks**

In `web/index.html`, add a compact parameter library section after `productLibrary`:

```html
      <section id="parameterLibrary" class="parameter-library" aria-label="材料参数库"></section>
```

- [ ] **Step 2: Add app state and fetch functions**

In `web/app.js`, add selectors:

```javascript
parameterLibrary: document.querySelector("#parameterLibrary"),
```

Add functions:

```javascript
async function loadMaterialProfiles(query = "") {
  if (!els.parameterLibrary) return;
  const response = await fetch(`/api/material-profiles?q=${encodeURIComponent(query)}&limit=40`);
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.error || "材料参数库读取失败");
  renderMaterialProfiles(payload.profiles || []);
}

async function loadMaterialProfileDetail(id) {
  const response = await fetch(`/api/material-profile?id=${encodeURIComponent(id)}`);
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.error || "材料参数详情读取失败");
  renderMaterialProfileDetail(payload.profile);
}
```

- [ ] **Step 3: Add renderers**

Add:

```javascript
function renderMaterialProfiles(profiles) {
  if (!els.parameterLibrary) return;
  if (!profiles.length) {
    els.parameterLibrary.innerHTML = `
      <article class="panel parameter-empty">
        <div class="panel-head"><strong>材料参数库</strong><span class="meta">待导入</span></div>
        <p>导入有沢资料和奥科泰/科泰顺资料后，这里会显示参数卡、来源文件和待补充项目。</p>
      </article>`;
    return;
  }
  els.parameterLibrary.innerHTML = `
    <article class="panel parameter-board">
      <div class="panel-head">
        <div><span class="meta">PARAMETERS</span><strong>材料参数库</strong></div>
        <span class="meta">${profiles.length} 张卡</span>
      </div>
      <div class="parameter-grid">
        ${profiles.map((profile) => `
          <button class="parameter-card" type="button" data-profile-id="${escapeHtml(profile.profile_id)}">
            <span class="meta">${escapeHtml(profile.supplier)} · ${escapeHtml(profile.material_family)}</span>
            <strong>${escapeHtml(profile.material_name)}</strong>
            <span>${escapeHtml(profile.parameter_summary.known)} / ${escapeHtml(profile.parameter_summary.total)} 参数已知</span>
            <em>${escapeHtml(profile.review_status === "reviewed" ? "已审核" : "需确认")}</em>
          </button>
        `).join("")}
      </div>
    </article>`;
}

function renderMaterialProfileDetail(profile) {
  const parameterRows = (profile.parameters || []).map((item) => `
    <tr>
      <th>${escapeHtml(item.label_zh)}</th>
      <td>${escapeHtml(item.value)} ${escapeHtml(item.unit)}</td>
      <td>${escapeHtml(item.confidence === "low" ? "需确认" : item.confidence)}</td>
      <td>${escapeHtml(item.source_file || "")}</td>
    </tr>
  `).join("");
  els.parameterLibrary.innerHTML = `
    <article class="panel parameter-detail">
      <div class="panel-head">
        <div><span class="meta">${escapeHtml(profile.supplier)} · ${escapeHtml(profile.material_family)}</span><strong>${escapeHtml(profile.material_name)}</strong></div>
        <button type="button" data-load-parameters>返回参数库</button>
      </div>
      <div class="parameter-table-wrap">
        <table class="parameter-table">
          <thead><tr><th>参数</th><th>值</th><th>状态</th><th>来源</th></tr></thead>
          <tbody>${parameterRows || `<tr><td colspan="4">参数待补充</td></tr>`}</tbody>
        </table>
      </div>
    </article>`;
}
```

- [ ] **Step 4: Wire interactions**

Add to document click handler:

```javascript
  const profileButton = event.target.closest("[data-profile-id]");
  if (profileButton) {
    loadMaterialProfileDetail(profileButton.dataset.profileId).catch((error) => setStatus("error", "参数详情失败", error.message));
    return;
  }
  if (event.target.closest("[data-load-parameters]")) {
    loadMaterialProfiles(els.searchInput.value.trim()).catch((error) => setStatus("error", "参数库失败", error.message));
    return;
  }
```

Call after initial product library load:

```javascript
loadMaterialProfiles().catch(() => {});
```

- [ ] **Step 5: Style parameter UI**

Add to `web/app.css`:

```css
.parameter-library {
  margin-top: 16px;
}

.parameter-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 10px;
}

.parameter-card {
  display: flex;
  min-height: 118px;
  flex-direction: column;
  align-items: flex-start;
  gap: 8px;
  padding: 12px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--surface);
  color: var(--ink);
  text-align: left;
  cursor: pointer;
}

.parameter-card strong {
  font-size: 15px;
}

.parameter-card em {
  margin-top: auto;
  font-style: normal;
  color: var(--warning-ink);
}

.parameter-table-wrap {
  overflow-x: auto;
}

.parameter-table {
  width: 100%;
  min-width: 680px;
  border-collapse: collapse;
}

.parameter-table th,
.parameter-table td {
  padding: 9px 10px;
  border-bottom: 1px solid var(--border);
  text-align: left;
  vertical-align: top;
}
```

- [ ] **Step 6: Run frontend syntax check**

```powershell
node --check web\app.js
```

Expected: no output, exit code 0.

- [ ] **Step 7: Commit**

```powershell
git add web\index.html web\app.js web\app.css
git commit -m "feat: add material parameter library ui"
```

---

## Task 7: Final Import, Verification, And Docs

**Files:**
- Modify: `README.md`
- Modify: `start_material_assistant.ps1`

- [ ] **Step 1: Update start script**

Modify `start_material_assistant.ps1` so it passes both knowledge folders when they exist:

```powershell
$knowledgeFolders = @(
  "D:\AriFile\有沢资料",
  "D:\AriFile\奥科泰，科泰顺"
)

foreach ($folder in $knowledgeFolders) {
  if (Test-Path -LiteralPath $folder) {
    $args += @("--import-knowledge-documents", $folder)
  }
}
```

- [ ] **Step 2: Update README**

Add section:

```markdown
## Import Material Knowledge

The app can index the first material-parameter knowledge layer from the extracted folders:

```powershell
python -m material_learning.app_server `
  --import-knowledge-documents "D:\AriFile\有沢资料" `
  --import-knowledge-documents "D:\AriFile\奥科泰，科泰顺" `
  --host 127.0.0.1 --port 8787
```

V1 creates source-backed material cards first. Extracted values always keep source files and confidence states; missing values show as `待补充`.
```

- [ ] **Step 3: Run full test suite**

```powershell
python -m unittest discover -s tests
```

Expected: all tests pass.

- [ ] **Step 4: Run syntax checks**

```powershell
Get-ChildItem -LiteralPath material_learning -Filter *.py | ForEach-Object { python -m py_compile $_.FullName }
node --check web\app.js
```

Expected: no errors.

- [ ] **Step 5: Run real local import**

Stop existing app server, then run:

```powershell
python -m material_learning.app_server `
  --import-inventory "C:\Users\Administrator\Desktop\产品进出存2026年6月份.xlsx" `
  --import-product-codes "C:\Users\Administrator\Desktop\内部产品编码表-更新26.1.27.xlsx" `
  --import-documents "D:\AriFile\AriFile.rar" `
  --import-knowledge-documents "D:\AriFile\有沢资料" `
  --import-knowledge-documents "D:\AriFile\奥科泰，科泰顺" `
  --host 127.0.0.1 --port 8787
```

Expected: server starts and prints non-zero knowledge document/profile imports.

- [ ] **Step 6: Browser smoke**

Use browser automation or manual check:

1. Open `http://127.0.0.1:8787/`.
2. Search `A23F` or `OKT-PI`.
3. Confirm parameter library shows material cards with source-backed status.
4. Click one card and confirm parameter table shows source file column.
5. Run customer advisor for `溢胶` and confirm evidence profiles are shown when matching profiles exist.
6. Mobile viewport `390x844`: confirm parameter card fits and only the parameter table scrolls horizontally.

- [ ] **Step 7: Commit docs/start script**

```powershell
git add README.md start_material_assistant.ps1
git commit -m "docs: describe material knowledge import"
```

- [ ] **Step 8: Push**

```powershell
git status --short --branch
git push origin main
```

Expected: branch clean and push succeeds.

---

## Self-Review Notes

- Spec coverage: the plan covers both selected material groups, evidence rules, data model, staged extraction, UI parameter cards, API endpoints, advisor evidence, import commands, and tests.
- Known V1 limit: PDF table extraction is not perfect OCR; plan intentionally starts with reliable filename/Excel/text patterns and visible `待补充` values.
- No invented values: all parameter rows require `source_path`; missing values are explicit low-confidence rows.
