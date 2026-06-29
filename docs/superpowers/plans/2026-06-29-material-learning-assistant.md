# Material Learning Assistant Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the first version of an independent local material learning assistant that imports product inventory data, indexes documents, searches products, and renders the approved dense desktop/mobile UI.

**Architecture:** Use a Python standard-library backend with focused modules for workbook import, spec parsing, SQLite persistence, document indexing, learning content, and HTTP APIs. Use a static HTML/CSS/JavaScript frontend served by the local backend, following the proven `D:\excel push` style without copying unrelated shipment-dashboard features.

**Tech Stack:** Python 3.14 standard library, SQLite, static HTML/CSS/JavaScript, `unittest`, local HTTP server.

---

## File Structure

- Create: `README.md` - startup and development instructions.
- Create: `PRODUCT.md` - product context for the new app.
- Create: `DESIGN.md` - visual system and UI direction.
- Create: `material_learning/__init__.py` - package marker.
- Create: `material_learning/xlsx_reader.py` - small XLSX reader for shared strings, sheet names, and rows.
- Create: `material_learning/spec_parser.py` - PI, AD, width, supplier, and category parsing.
- Create: `material_learning/inventory_importer.py` - imports product code workbooks and monthly inventory workbooks.
- Create: `material_learning/store.py` - SQLite schema and query layer.
- Create: `material_learning/document_indexer.py` - document scan and report classification.
- Create: `material_learning/learning_content.py` - seed learning cards and lookup helpers.
- Create: `material_learning/app_server.py` - local HTTP API and static file server.
- Create: `web/index.html` - app shell markup.
- Create: `web/app.css` - refined dense workbench and responsive segmented mobile UI.
- Create: `web/app.js` - API calls and rendering.
- Create: `data/learning_cards.json` - first-version learning content seed.
- Create: `tests/test_xlsx_reader.py` - workbook reader tests.
- Create: `tests/test_spec_parser.py` - spec parser tests.
- Create: `tests/test_inventory_importer.py` - inventory import tests.
- Create: `tests/test_store.py` - SQLite persistence and search tests.
- Create: `tests/test_document_indexer.py` - document indexing tests.
- Create: `tests/test_learning_content.py` - learning card tests.
- Create: `tests/test_app_server.py` - API payload tests.

## Task 1: Project Context And Package Skeleton

**Files:**
- Create: `README.md`
- Create: `PRODUCT.md`
- Create: `DESIGN.md`
- Create: `material_learning/__init__.py`
- Create: `data/learning_cards.json`

- [ ] **Step 1: Write project context files**

Create `README.md`:

```markdown
# 材料学习助手

本项目是一个本地运行的电子电路材料学习与查询工具。第一版面向新人销售，支持内部编码查询、材料参数解释、库存进出信息、资料证据状态和学习路径。

## Development

```powershell
python -m unittest discover -s tests -v
python -m material_learning.app_server --host 127.0.0.1 --port 8787
```

Open `http://127.0.0.1:8787/`.
```

Create `PRODUCT.md`:

```markdown
# Product

## Register

product

## Users

New sales staff in the electronic circuit materials industry who need to quickly understand internal product codes, material usage, specifications, customer-ready documents, and sales explanations during daily work.

## Product Purpose

The product is a local material learning assistant. It turns internal product codes, warehouse specifications, inventory movement, and evidence documents into a searchable workbench. Success means a salesperson can search one product and immediately understand what it is, how to explain it, how much inventory moved, and which documents are ready for customers.

## Brand Personality

Calm, precise, practical.

## Anti-references

Avoid marketing-page styling, decorative dashboards, generic AI gradients, oversized hero sections, dark technical themes, and interfaces that hide exact product data behind decoration.

## Design Principles

- Search is the fastest path into learning.
- Every explanation must stay tied to product evidence.
- Missing or uncertain data must be visible.
- Desktop can be dense when the structure is clear.
- Mobile should focus one task at a time.

## Accessibility & Inclusion

Use readable Chinese UI text, strong contrast, keyboard-accessible controls, visible focus states, and reduced-motion safe transitions.
```

Create `DESIGN.md`:

```markdown
# Design

## Visual Direction

Dense local business workbench with a light neutral background, white data panels, dark readable text, and a restrained teal accent inherited from the existing shipment dashboard family.

## Typography

Use `"Microsoft YaHei", "Segoe UI", system-ui, sans-serif`. Product UI uses fixed font sizes: 12px metadata, 13px compact table text, 14px body text, 16px section headings, and 22-26px screen headings.

## Color Tokens

- Background: `#f3f7f7`
- Sidebar: `#eaf3f2`
- Surface: `#ffffff`
- Surface Muted: `#f5f8f8`
- Ink: `#142629`
- Muted Ink: `#607174`
- Border: `#d2e1e2`
- Accent: `#087f8c`
- Accent Dark: `#05616a`
- Accent Soft: `#dff3f5`
- Warning Surface: `#fff9eb`
- Warning Ink: `#8a5b13`
- Error Surface: `#fff5f4`
- Error Ink: `#b42318`

## Components

- Sidebar navigation with stable icon vocabulary.
- Global command bar with search, filter, sync, and export actions.
- Product identity card.
- Inventory movement card.
- Document status matrix.
- Learning explanation card.
- Sales Q&A card.
- Next action card.
- Dense product table.
- Mobile segmented tabs: 产品, 学习, 资料, 客户.

## Layout

Desktop uses a two-column shell: left sidebar and main workbench. The main workbench uses a command bar, three-column primary grid, three-card insight strip, and dense table. Mobile collapses to top bar, search, segmented tabs, and one stacked content panel per tab.

## States

- Empty: explain that the user should import inventory workbooks or document folders.
- Loading: use inline skeleton rows and disabled buttons.
- Warning: show amber badges for uncertain document links or unparsed specs.
- Error: show exact missing sheet, missing column, unreadable archive, or missing file.
- Success: show linked document counts, learning progress, and product data immediately.
```

Create `material_learning/__init__.py`:

```python
"""Material learning assistant package."""
```

Create `data/learning_cards.json`:

```json
[
  {
    "category": "补强片",
    "summary": "补强片用于提升 FPC 局部硬度和装配支撑。",
    "key_parameters": ["PI 厚度", "AD 胶厚", "宽度 W", "贴合位置"],
    "sales_talk": "先确认客户贴合位置、硬度要求、厚度、宽度和是否需要报告资料。",
    "common_questions": [
      {
        "question": "补强片和覆盖膜有什么区别？",
        "answer": "补强片偏机械支撑和局部硬度，覆盖膜偏线路保护和绝缘。"
      }
    ],
    "related_categories": ["覆盖膜", "纯胶膜"]
  },
  {
    "category": "覆盖膜",
    "summary": "覆盖膜用于 FPC 线路保护、绝缘和表面防护。",
    "key_parameters": ["PI 厚度", "胶厚", "宽度", "耐温", "阻燃"],
    "sales_talk": "沟通时重点确认线路保护要求、压合条件、胶厚和客户认证资料。",
    "common_questions": [
      {
        "question": "覆盖膜选型先看什么？",
        "answer": "先看 PI 和胶厚组合，再确认宽度、颜色、压合条件和认证要求。"
      }
    ],
    "related_categories": ["补强片", "纯胶膜"]
  },
  {
    "category": "纯胶膜",
    "summary": "纯胶膜主要用于层间粘接或结构粘接。",
    "key_parameters": ["胶厚 AD", "胶系", "宽度", "流动性"],
    "sales_talk": "先确认粘接对象、胶厚、压合条件和是否需要低流动或特殊胶系。",
    "common_questions": [
      {
        "question": "纯胶膜为什么没有 PI？",
        "answer": "纯胶膜重点是胶层本身，不含 PI 膜基材。"
      }
    ],
    "related_categories": ["覆盖膜", "基材 / FCCL"]
  },
  {
    "category": "基材 / FCCL",
    "summary": "基材或 FCCL 是 FPC 的基础导电和绝缘结构材料。",
    "key_parameters": ["铜箔类型", "PI 厚度", "铜厚", "单双面"],
    "sales_talk": "先确认客户需要单面还是双面、铜箔类型、铜厚和 PI 厚度。",
    "common_questions": [
      {
        "question": "FCCL 和补强片有什么关系？",
        "answer": "FCCL 是线路基础材料，补强片是局部支撑材料，使用位置和功能不同。"
      }
    ],
    "related_categories": ["补强片", "覆盖膜"]
  },
  {
    "category": "屏蔽膜",
    "summary": "屏蔽膜用于降低电磁干扰并提升信号稳定性。",
    "key_parameters": ["屏蔽效能", "厚度", "接地方式", "压合条件"],
    "sales_talk": "先确认客户 EMI 问题、屏蔽效能要求和结构空间。",
    "common_questions": [
      {
        "question": "屏蔽膜主要解决什么问题？",
        "answer": "主要解决电磁干扰和信号稳定性问题。"
      }
    ],
    "related_categories": ["基材 / FCCL"]
  },
  {
    "category": "有沢材料",
    "summary": "有沢材料是代理材料，需要按供应商资料和客户应用场景管理。",
    "key_parameters": ["供应商型号", "材料类型", "认证资料", "客户应用"],
    "sales_talk": "先确认有沢原厂型号、对应内部编码、客户用途和可发资料版本。",
    "common_questions": [
      {
        "question": "有沢材料资料怎么发客户？",
        "answer": "先确认资料状态是客户可发版，再按产品或系列发送对应报告。"
      }
    ],
    "related_categories": ["补强片", "覆盖膜", "基材 / FCCL"]
  }
]
```

- [ ] **Step 2: Run baseline test discovery**

Run:

```powershell
python -m unittest discover -s tests -v
```

Expected: command may report `Ran 0 tests` until tests are added, or fail because `tests` does not exist. If it fails only because there is no `tests` directory, continue to Task 2.

- [ ] **Step 3: Commit skeleton**

Run:

```powershell
git add README.md PRODUCT.md DESIGN.md material_learning/__init__.py data/learning_cards.json
git commit -m "docs: add material assistant product context"
```

Expected: commit succeeds with the five created files.

## Task 2: XLSX Reader

**Files:**
- Create: `material_learning/xlsx_reader.py`
- Create: `tests/test_xlsx_reader.py`

- [ ] **Step 1: Write failing XLSX reader tests**

Create `tests/test_xlsx_reader.py`:

```python
import tempfile
import unittest
import zipfile
from pathlib import Path

from material_learning.xlsx_reader import read_sheet_rows, sheet_paths


def write_xlsx(path: Path, sheets: dict[str, list[list[object]]]) -> None:
    sheet_entries = []
    workbook_sheets = []
    rels = []
    for idx, (name, rows) in enumerate(sheets.items(), start=1):
        cells = []
        for row_idx, row in enumerate(rows, start=1):
            cell_xml = []
            for col_idx, value in enumerate(row, start=1):
                ref = f"{chr(64 + col_idx)}{row_idx}"
                if isinstance(value, (int, float)):
                    cell_xml.append(f'<c r="{ref}"><v>{value}</v></c>')
                else:
                    escaped = str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                    cell_xml.append(f'<c r="{ref}" t="inlineStr"><is><t>{escaped}</t></is></c>')
            cells.append(f'<row r="{row_idx}">{"".join(cell_xml)}</row>')
        sheet_entries.append((f"xl/worksheets/sheet{idx}.xml", f'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>{"".join(cells)}</sheetData></worksheet>'))
        workbook_sheets.append(f'<sheet name="{name}" sheetId="{idx}" r:id="rId{idx}"/>')
        rels.append(f'<Relationship Id="rId{idx}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{idx}.xml"/>')
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("[Content_Types].xml", '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"></Types>')
        archive.writestr("xl/workbook.xml", f'<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>{"".join(workbook_sheets)}</sheets></workbook>')
        archive.writestr("xl/_rels/workbook.xml.rels", f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{"".join(rels)}</Relationships>')
        for entry, xml in sheet_entries:
            archive.writestr(entry, xml)


class XlsxReaderTest(unittest.TestCase):
    def test_sheet_paths_returns_named_sheets(self):
        with tempfile.TemporaryDirectory() as tmp:
            workbook = Path(tmp) / "sample.xlsx"
            write_xlsx(workbook, {"进出存月报表": [["产品编码"]], "Sheet2": [["x"]]})

            paths = sheet_paths(workbook)

            self.assertIn("进出存月报表", paths)
            self.assertIn("Sheet2", paths)

    def test_read_sheet_rows_handles_inline_strings_and_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            workbook = Path(tmp) / "sample.xlsx"
            write_xlsx(workbook, {"进出存月报表": [["产品编码", "本月进货"], ["AUJ2001", 436]]})

            rows = read_sheet_rows(workbook, "进出存月报表")

            self.assertEqual(rows[0], ["产品编码", "本月进货"])
            self.assertEqual(rows[1], ["AUJ2001", "436"])


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
python -m unittest tests.test_xlsx_reader -v
```

Expected: FAIL with `ModuleNotFoundError` or import error for `material_learning.xlsx_reader`.

- [ ] **Step 3: Implement XLSX reader**

Create `material_learning/xlsx_reader.py`:

```python
from __future__ import annotations

from pathlib import Path
import re
import xml.etree.ElementTree as ET
import zipfile


NS = {
    "main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}
OFFICE_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def _read_shared_strings(archive: zipfile.ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in archive.namelist():
        return []
    root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
    values: list[str] = []
    for item in root.findall("main:si", NS):
        text = "".join(node.text or "" for node in item.iter(f"{{{NS['main']}}}t"))
        values.append(text)
    return values


def sheet_paths(path: Path | str) -> dict[str, str]:
    workbook = Path(path)
    with zipfile.ZipFile(workbook) as archive:
        book = ET.fromstring(archive.read("xl/workbook.xml"))
        rels = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        rel_targets = {rel.attrib["Id"]: rel.attrib["Target"] for rel in rels}
        result: dict[str, str] = {}
        for sheet in book.findall("main:sheets/main:sheet", NS):
            name = sheet.attrib["name"]
            rid = sheet.attrib[f"{{{OFFICE_REL}}}id"]
            target = rel_targets[rid]
            if target.startswith("/"):
                result[name] = target.lstrip("/")
            else:
                result[name] = "xl/" + target
        return result


def _column_index(cell_ref: str) -> int:
    letters = re.sub(r"[^A-Z]", "", cell_ref.upper())
    value = 0
    for letter in letters:
        value = value * 26 + (ord(letter) - ord("A") + 1)
    return max(value - 1, 0)


def _cell_value(cell: ET.Element, shared_strings: list[str]) -> str:
    cell_type = cell.attrib.get("t")
    if cell_type == "inlineStr":
        return "".join(node.text or "" for node in cell.iter(f"{{{NS['main']}}}t")).strip()
    value = cell.find("main:v", NS)
    text = "" if value is None else value.text or ""
    if cell_type == "s" and text.isdigit():
        return shared_strings[int(text)].strip()
    return text.strip()


def read_sheet_rows(path: Path | str, sheet_name: str) -> list[list[str]]:
    workbook = Path(path)
    with zipfile.ZipFile(workbook) as archive:
        paths = sheet_paths(workbook)
        if sheet_name not in paths:
            raise ValueError(f"Workbook does not contain sheet: {sheet_name}")
        shared_strings = _read_shared_strings(archive)
        root = ET.fromstring(archive.read(paths[sheet_name]))
        rows: list[list[str]] = []
        for row in root.findall("main:sheetData/main:row", NS):
            values: list[str] = []
            for cell in row.findall("main:c", NS):
                ref = cell.attrib.get("r", "A1")
                idx = _column_index(ref)
                while len(values) <= idx:
                    values.append("")
                values[idx] = _cell_value(cell, shared_strings)
            rows.append(values)
        return rows
```

- [ ] **Step 4: Run XLSX reader tests**

Run:

```powershell
python -m unittest tests.test_xlsx_reader -v
```

Expected: PASS, 2 tests.

- [ ] **Step 5: Commit XLSX reader**

Run:

```powershell
git add material_learning/xlsx_reader.py tests/test_xlsx_reader.py
git commit -m "feat: add xlsx reader"
```

Expected: commit succeeds.

## Task 3: Specification Parser

**Files:**
- Create: `material_learning/spec_parser.py`
- Create: `tests/test_spec_parser.py`

- [ ] **Step 1: Write failing spec parser tests**

Create `tests/test_spec_parser.py`:

```python
import unittest

from material_learning.spec_parser import parse_spec, derive_category


class SpecParserTest(unittest.TestCase):
    def test_parse_spec_extracts_pi_ad_and_width(self):
        facts = parse_spec("宇部补强，PI=2mil,AD=25um,W250mm")

        self.assertEqual(facts["pi_thickness"], "2mil")
        self.assertEqual(facts["ad_thickness"], "25um")
        self.assertEqual(facts["width"], "250mm")
        self.assertEqual(facts["supplier"], "宇部")

    def test_parse_spec_handles_full_width_punctuation(self):
        facts = parse_spec("SKC补强，PI=8mil，AD=25um，W514mm")

        self.assertEqual(facts["pi_thickness"], "8mil")
        self.assertEqual(facts["ad_thickness"], "25um")
        self.assertEqual(facts["width"], "514mm")

    def test_derive_category_uses_chinese_keywords(self):
        self.assertEqual(derive_category("KTS-PI2025UIH1-2", "宇部补强，PI=2mil"), "补强片")
        self.assertEqual(derive_category("AE15P-25KA", "纯胶膜，AD=25,W250"), "纯胶膜")
        self.assertEqual(derive_category("IF-FD131218NFJ1", "双面压延铜"), "基材 / FCCL")


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
python -m unittest tests.test_spec_parser -v
```

Expected: FAIL because `material_learning.spec_parser` does not exist.

- [ ] **Step 3: Implement spec parser**

Create `material_learning/spec_parser.py`:

```python
from __future__ import annotations

import re


SUPPLIER_KEYWORDS = ["有沢", "宇部", "SKC", "科泰顺", "奥科泰", "松下", "联茂", "殷田"]


def _normalize(text: str) -> str:
    return (
        str(text or "")
        .replace("，", ",")
        .replace("：", ":")
        .replace("＝", "=")
        .replace("（", "(")
        .replace("）", ")")
    )


def _match(pattern: str, text: str) -> str:
    found = re.search(pattern, text, flags=re.IGNORECASE)
    if not found:
        return ""
    return found.group(1).replace(" ", "")


def parse_spec(spec: str) -> dict[str, str]:
    text = _normalize(spec)
    supplier = next((name for name in SUPPLIER_KEYWORDS if name in text), "")
    return {
        "pi_thickness": _match(r"\bPI\s*=\s*([0-9.]+\s*(?:mil|um|μm))", text),
        "ad_thickness": _match(r"\bAD\s*=\s*([0-9.]+\s*(?:mil|um|μm)?)", text),
        "width": _match(r"\bW\s*([0-9.]+\s*mm)", text),
        "supplier": supplier,
        "raw_spec": str(spec or "").strip(),
    }


def derive_category(product_name: str, spec: str) -> str:
    text = f"{product_name or ''} {spec or ''}".lower()
    compact = re.sub(r"\s+", "", text)
    if any(token in text for token in ["屏蔽膜", "emi"]):
        return "屏蔽膜"
    if any(token in text for token in ["覆盖膜", "保护膜", "coverlay", "cvl"]):
        return "覆盖膜"
    if "纯胶" in text or "bonding sheet" in text:
        return "纯胶膜"
    if any(token in text for token in ["基材", "fccl", "压延铜", "电解铜", "铜箔", "双面", "单面"]):
        return "基材 / FCCL"
    if "有沢" in text or "arisawa" in text:
        return "有沢材料"
    if "补强" in text or re.search(r"(?:OKT|KTS)-PI\d{4,5}", compact, flags=re.IGNORECASE):
        return "补强片"
    return "其他"
```

- [ ] **Step 4: Run spec parser tests**

Run:

```powershell
python -m unittest tests.test_spec_parser -v
```

Expected: PASS, 3 tests.

- [ ] **Step 5: Commit spec parser**

Run:

```powershell
git add material_learning/spec_parser.py tests/test_spec_parser.py
git commit -m "feat: parse material specifications"
```

Expected: commit succeeds.

## Task 4: Inventory Importer

**Files:**
- Create: `material_learning/inventory_importer.py`
- Create: `tests/test_inventory_importer.py`

- [ ] **Step 1: Write failing importer tests**

Create `tests/test_inventory_importer.py`:

```python
import tempfile
import unittest
from pathlib import Path

from material_learning.inventory_importer import import_inventory
from tests.test_xlsx_reader import write_xlsx


class InventoryImporterTest(unittest.TestCase):
    def test_import_inventory_reads_monthly_inventory_sheet(self):
        with tempfile.TemporaryDirectory() as tmp:
            workbook = Path(tmp) / "inventory.xlsx"
            write_xlsx(
                workbook,
                {
                    "进出存月报表": [
                        ["标题"],
                        ["原产品名称", "原规格", "新产品名称", "新规格", "产品编码", "产品名称", "产品规格", "单位", "上  月  结  存", "本  月  进  货", "本  月  出  货", "本  月  结  存"],
                        ["OKT-PI2025(U)", "OKT-PI2025(U)", "KTS-PI2025UIP1-2", "宇部补强，PI=2mil,AD=25um,W250mm", "AUJ2001", "KTS-PI2025UIH1-2", "宇部补强，PI=2mil,AD=25um,W250mm", "㎡", 125, 436, 373.5, 187.5],
                    ]
                },
            )

            result = import_inventory(workbook)

            self.assertEqual(len(result.products), 1)
            self.assertEqual(result.products[0]["internal_code"], "AUJ2001")
            self.assertEqual(result.products[0]["category"], "补强片")
            self.assertEqual(result.movements[0]["closing_qty"], 187.5)

    def test_import_inventory_requires_monthly_sheet(self):
        with tempfile.TemporaryDirectory() as tmp:
            workbook = Path(tmp) / "inventory.xlsx"
            write_xlsx(workbook, {"Sheet1": [["产品编码"]]})

            with self.assertRaisesRegex(ValueError, "进出存月报表"):
                import_inventory(workbook)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
python -m unittest tests.test_inventory_importer -v
```

Expected: FAIL because `material_learning.inventory_importer` does not exist.

- [ ] **Step 3: Implement inventory importer**

Create `material_learning/inventory_importer.py`:

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

from .spec_parser import derive_category, parse_spec
from .xlsx_reader import read_sheet_rows, sheet_paths


MONTHLY_SHEET = "进出存月报表"


@dataclass
class InventoryImport:
    products: list[dict]
    movements: list[dict]


def _norm(value: str) -> str:
    return re.sub(r"\s+", "", str(value or "").strip())


def _number(value: str) -> float:
    text = str(value or "").strip()
    if not text:
        return 0.0
    try:
        return float(text)
    except ValueError:
        return 0.0


def _find_header(rows: list[list[str]]) -> tuple[int, dict[str, int]]:
    for idx, row in enumerate(rows[:40]):
        headers = {_norm(value): col for col, value in enumerate(row) if _norm(value)}
        if "产品编码" in headers and "产品名称" in headers and "产品规格" in headers:
            return idx, headers
    raise ValueError("No product header row found in 进出存月报表")


def _cell(row: list[str], headers: dict[str, int], name: str) -> str:
    idx = headers.get(_norm(name))
    if idx is None or idx >= len(row):
        return ""
    return str(row[idx] or "").strip()


def import_inventory(path: Path | str) -> InventoryImport:
    workbook = Path(path)
    if MONTHLY_SHEET not in sheet_paths(workbook):
        raise ValueError(f"Workbook does not contain sheet: {MONTHLY_SHEET}")
    rows = read_sheet_rows(workbook, MONTHLY_SHEET)
    header_idx, headers = _find_header(rows)
    products: list[dict] = []
    movements: list[dict] = []
    seen: set[str] = set()
    for row in rows[header_idx + 1 :]:
        code = _cell(row, headers, "产品编码")
        if not code or code in seen:
            continue
        seen.add(code)
        name = _cell(row, headers, "产品名称")
        spec = _cell(row, headers, "产品规格")
        facts = parse_spec(spec)
        products.append(
            {
                "internal_code": code,
                "product_name": name,
                "product_spec": spec,
                "category": derive_category(name, spec),
                "supplier": facts["supplier"],
                "unit": _cell(row, headers, "单位"),
                "source_workbook": str(workbook),
                "source_sheet": MONTHLY_SHEET,
                "pi_thickness": facts["pi_thickness"],
                "ad_thickness": facts["ad_thickness"],
                "width": facts["width"],
            }
        )
        movements.append(
            {
                "internal_code": code,
                "period": workbook.stem,
                "opening_qty": _number(_cell(row, headers, "上月结存")),
                "in_qty": _number(_cell(row, headers, "本月进货")),
                "out_qty": _number(_cell(row, headers, "本月出货")),
                "closing_qty": _number(_cell(row, headers, "本月结存")),
                "safety_stock": _number(_cell(row, headers, "安全库存")),
                "warning": _cell(row, headers, "警告"),
            }
        )
    return InventoryImport(products=products, movements=movements)
```

- [ ] **Step 4: Run importer tests**

Run:

```powershell
python -m unittest tests.test_inventory_importer -v
```

Expected: PASS, 2 tests.

- [ ] **Step 5: Commit importer**

Run:

```powershell
git add material_learning/inventory_importer.py tests/test_inventory_importer.py
git commit -m "feat: import monthly inventory workbook"
```

Expected: commit succeeds.

## Task 5: SQLite Store And Search

**Files:**
- Create: `material_learning/store.py`
- Create: `tests/test_store.py`

- [ ] **Step 1: Write failing store tests**

Create `tests/test_store.py`:

```python
import tempfile
import unittest
from pathlib import Path

from material_learning.store import MaterialStore


class StoreTest(unittest.TestCase):
    def test_save_and_search_product(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_products(
                [
                    {
                        "internal_code": "AUJ2001",
                        "product_name": "KTS-PI2025UIH1-2",
                        "product_spec": "宇部补强，PI=2mil,AD=25um,W250mm",
                        "category": "补强片",
                        "supplier": "宇部",
                        "unit": "㎡",
                        "source_workbook": "inventory.xlsx",
                        "source_sheet": "进出存月报表",
                        "pi_thickness": "2mil",
                        "ad_thickness": "25um",
                        "width": "250mm",
                    }
                ]
            )
            store.save_movements(
                [
                    {
                        "internal_code": "AUJ2001",
                        "period": "2026-06",
                        "opening_qty": 125,
                        "in_qty": 436,
                        "out_qty": 373.5,
                        "closing_qty": 187.5,
                        "safety_stock": 0,
                        "warning": "",
                    }
                ]
            )

            result = store.search("AUJ2001")

            self.assertEqual(result[0]["internal_code"], "AUJ2001")
            self.assertEqual(result[0]["movement"]["closing_qty"], 187.5)

    def test_search_matches_spec_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_products(
                [
                    {
                        "internal_code": "AUJ2001",
                        "product_name": "KTS-PI2025UIH1-2",
                        "product_spec": "宇部补强，PI=2mil,AD=25um,W250mm",
                        "category": "补强片",
                        "supplier": "宇部",
                        "unit": "㎡",
                        "source_workbook": "inventory.xlsx",
                        "source_sheet": "进出存月报表",
                        "pi_thickness": "2mil",
                        "ad_thickness": "25um",
                        "width": "250mm",
                    }
                ]
            )

            result = store.search("W250")

            self.assertEqual([row["internal_code"] for row in result], ["AUJ2001"])


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
python -m unittest tests.test_store -v
```

Expected: FAIL because `material_learning.store` does not exist.

- [ ] **Step 3: Implement SQLite store**

Create `material_learning/store.py`:

```python
from __future__ import annotations

from pathlib import Path
import sqlite3


class MaterialStore:
    def __init__(self, path: Path | str):
        self.path = Path(path)

    def _connect(self) -> sqlite3.Connection:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def ensure_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS products (
                    internal_code TEXT PRIMARY KEY,
                    product_name TEXT NOT NULL,
                    product_spec TEXT NOT NULL,
                    category TEXT NOT NULL,
                    supplier TEXT NOT NULL,
                    unit TEXT NOT NULL,
                    source_workbook TEXT NOT NULL,
                    source_sheet TEXT NOT NULL,
                    pi_thickness TEXT NOT NULL,
                    ad_thickness TEXT NOT NULL,
                    width TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS product_movements (
                    internal_code TEXT PRIMARY KEY,
                    period TEXT NOT NULL,
                    opening_qty REAL NOT NULL,
                    in_qty REAL NOT NULL,
                    out_qty REAL NOT NULL,
                    closing_qty REAL NOT NULL,
                    safety_stock REAL NOT NULL,
                    warning TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_products_name ON products(product_name);
                CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
                CREATE INDEX IF NOT EXISTS idx_products_supplier ON products(supplier);
                """
            )

    def save_products(self, products: list[dict]) -> None:
        with self._connect() as conn:
            conn.executemany(
                """
                INSERT INTO products (
                    internal_code, product_name, product_spec, category, supplier, unit,
                    source_workbook, source_sheet, pi_thickness, ad_thickness, width
                ) VALUES (
                    :internal_code, :product_name, :product_spec, :category, :supplier, :unit,
                    :source_workbook, :source_sheet, :pi_thickness, :ad_thickness, :width
                )
                ON CONFLICT(internal_code) DO UPDATE SET
                    product_name=excluded.product_name,
                    product_spec=excluded.product_spec,
                    category=excluded.category,
                    supplier=excluded.supplier,
                    unit=excluded.unit,
                    source_workbook=excluded.source_workbook,
                    source_sheet=excluded.source_sheet,
                    pi_thickness=excluded.pi_thickness,
                    ad_thickness=excluded.ad_thickness,
                    width=excluded.width
                """,
                products,
            )

    def save_movements(self, movements: list[dict]) -> None:
        with self._connect() as conn:
            conn.executemany(
                """
                INSERT INTO product_movements (
                    internal_code, period, opening_qty, in_qty, out_qty, closing_qty, safety_stock, warning
                ) VALUES (
                    :internal_code, :period, :opening_qty, :in_qty, :out_qty, :closing_qty, :safety_stock, :warning
                )
                ON CONFLICT(internal_code) DO UPDATE SET
                    period=excluded.period,
                    opening_qty=excluded.opening_qty,
                    in_qty=excluded.in_qty,
                    out_qty=excluded.out_qty,
                    closing_qty=excluded.closing_qty,
                    safety_stock=excluded.safety_stock,
                    warning=excluded.warning
                """,
                movements,
            )

    def search(self, query: str, limit: int = 20) -> list[dict]:
        text = f"%{str(query or '').strip()}%"
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT p.*, m.period, m.opening_qty, m.in_qty, m.out_qty, m.closing_qty, m.safety_stock, m.warning
                FROM products p
                LEFT JOIN product_movements m ON m.internal_code = p.internal_code
                WHERE p.internal_code LIKE ?
                   OR p.product_name LIKE ?
                   OR p.product_spec LIKE ?
                   OR p.category LIKE ?
                   OR p.supplier LIKE ?
                ORDER BY
                  CASE WHEN p.internal_code = ? THEN 0 ELSE 1 END,
                  p.internal_code
                LIMIT ?
                """,
                (text, text, text, text, text, str(query or "").strip(), limit),
            ).fetchall()
        result: list[dict] = []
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
            result.append(item)
        return result
```

- [ ] **Step 4: Run store tests**

Run:

```powershell
python -m unittest tests.test_store -v
```

Expected: PASS, 2 tests.

- [ ] **Step 5: Commit store**

Run:

```powershell
git add material_learning/store.py tests/test_store.py
git commit -m "feat: add material store search"
```

Expected: commit succeeds.

## Task 6: Document Indexer

**Files:**
- Create: `material_learning/document_indexer.py`
- Create: `tests/test_document_indexer.py`

- [ ] **Step 1: Write failing document indexer tests**

Create `tests/test_document_indexer.py`:

```python
import tempfile
import unittest
from pathlib import Path

from material_learning.document_indexer import classify_document, scan_documents


class DocumentIndexerTest(unittest.TestCase):
    def test_classify_document_detects_report_types(self):
        self.assertEqual(classify_document("OKT-PI8025 MSDS 中英文.pdf")["document_type"], "MSDS")
        self.assertEqual(classify_document("PI补强 TSCA 报告 2026.05.30.pdf")["document_type"], "TSCA")
        self.assertEqual(classify_document("IATF 16949 2016 中文.pdf")["document_type"], "IATF")

    def test_scan_documents_indexes_supported_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "OKT-PI8025 MSDS 中英文.pdf").write_bytes(b"pdf")
            (root / "Thumbs.db").write_bytes(b"ignore")

            docs = scan_documents(root)

            self.assertEqual(len(docs), 1)
            self.assertEqual(docs[0]["document_type"], "MSDS")
            self.assertEqual(docs[0]["status"], "ready")


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
python -m unittest tests.test_document_indexer -v
```

Expected: FAIL because `material_learning.document_indexer` does not exist.

- [ ] **Step 3: Implement document indexer**

Create `material_learning/document_indexer.py`:

```python
from __future__ import annotations

from pathlib import Path
import re


SUPPORTED_EXTENSIONS = {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".zip", ".rar"}
DOCUMENT_TYPES = [
    ("MSDS", ["msds", "安全资料"]),
    ("SGS", ["sgs"]),
    ("TSCA", ["tsca"]),
    ("PFOS", ["pfos"]),
    ("CTI", ["cti"]),
    ("IATF", ["iatf", "16949"]),
]


def classify_document(file_name: str) -> dict[str, str]:
    name = str(file_name or "")
    lower = name.lower()
    doc_type = "其他"
    for candidate, keywords in DOCUMENT_TYPES:
        if any(keyword in lower or keyword in name for keyword in keywords):
            doc_type = candidate
            break
    date_match = re.search(r"(20\d{2})[.\-年_ ]?(\d{1,2})?[.\-月_ ]?(\d{1,2})?", name)
    report_date = ""
    if date_match:
        year, month, day = date_match.group(1), date_match.group(2), date_match.group(3)
        if month and day:
            report_date = f"{year}-{int(month):02d}-{int(day):02d}"
        elif month:
            report_date = f"{year}-{int(month):02d}"
        else:
            report_date = year
    return {
        "file_name": name,
        "document_type": doc_type,
        "report_date": report_date,
        "status": "ready" if doc_type != "其他" else "needs_confirmation",
        "customer_ready": "false",
    }


def scan_documents(root: Path | str) -> list[dict]:
    base = Path(root)
    docs: list[dict] = []
    for path in base.rglob("*"):
        if not path.is_file():
            continue
        if path.name.lower() == "thumbs.db":
            continue
        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        item = classify_document(path.name)
        item["file_path"] = str(path)
        docs.append(item)
    return sorted(docs, key=lambda item: item["file_path"])
```

- [ ] **Step 4: Run document indexer tests**

Run:

```powershell
python -m unittest tests.test_document_indexer -v
```

Expected: PASS, 2 tests.

- [ ] **Step 5: Commit document indexer**

Run:

```powershell
git add material_learning/document_indexer.py tests/test_document_indexer.py
git commit -m "feat: index material documents"
```

Expected: commit succeeds.

## Task 7: Learning Content

**Files:**
- Create: `material_learning/learning_content.py`
- Create: `tests/test_learning_content.py`

- [ ] **Step 1: Write failing learning content tests**

Create `tests/test_learning_content.py`:

```python
import tempfile
import unittest
from pathlib import Path

from material_learning.learning_content import load_learning_cards, card_for_category


class LearningContentTest(unittest.TestCase):
    def test_load_learning_cards(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cards.json"
            path.write_text('[{"category":"补强片","summary":"用于支撑","key_parameters":[],"sales_talk":"确认用途","common_questions":[],"related_categories":[]}]', encoding="utf-8")

            cards = load_learning_cards(path)

            self.assertEqual(cards[0]["category"], "补强片")

    def test_card_for_category_returns_fallback(self):
        cards = [{"category": "补强片", "summary": "用于支撑", "key_parameters": [], "sales_talk": "确认用途", "common_questions": [], "related_categories": []}]

        card = card_for_category(cards, "未知")

        self.assertEqual(card["category"], "未知")
        self.assertIn("还没有", card["summary"])


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
python -m unittest tests.test_learning_content -v
```

Expected: FAIL because `material_learning.learning_content` does not exist.

- [ ] **Step 3: Implement learning content helpers**

Create `material_learning/learning_content.py`:

```python
from __future__ import annotations

import json
from pathlib import Path


def load_learning_cards(path: Path | str) -> list[dict]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("Learning cards file must contain a list")
    return data


def card_for_category(cards: list[dict], category: str) -> dict:
    wanted = str(category or "其他").strip() or "其他"
    for card in cards:
        if card.get("category") == wanted:
            return card
    return {
        "category": wanted,
        "summary": f"{wanted} 还没有学习卡片，需要整理用途、参数和销售问答。",
        "key_parameters": [],
        "sales_talk": "先确认客户用途、规格参数和资料要求。",
        "common_questions": [],
        "related_categories": [],
    }
```

- [ ] **Step 4: Run learning content tests**

Run:

```powershell
python -m unittest tests.test_learning_content -v
```

Expected: PASS, 2 tests.

- [ ] **Step 5: Commit learning content**

Run:

```powershell
git add material_learning/learning_content.py tests/test_learning_content.py
git commit -m "feat: add learning content cards"
```

Expected: commit succeeds.

## Task 8: Local API Server

**Files:**
- Create: `material_learning/app_server.py`
- Create: `tests/test_app_server.py`

- [ ] **Step 1: Write failing API payload test**

Create `tests/test_app_server.py`:

```python
import tempfile
import unittest
from pathlib import Path

from material_learning.app_server import build_search_payload
from material_learning.store import MaterialStore


class AppServerTest(unittest.TestCase):
    def test_build_search_payload_includes_learning_card(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_products(
                [
                    {
                        "internal_code": "AUJ2001",
                        "product_name": "KTS-PI2025UIH1-2",
                        "product_spec": "宇部补强，PI=2mil,AD=25um,W250mm",
                        "category": "补强片",
                        "supplier": "宇部",
                        "unit": "㎡",
                        "source_workbook": "inventory.xlsx",
                        "source_sheet": "进出存月报表",
                        "pi_thickness": "2mil",
                        "ad_thickness": "25um",
                        "width": "250mm",
                    }
                ]
            )
            cards = [{"category": "补强片", "summary": "用于支撑", "key_parameters": [], "sales_talk": "确认用途", "common_questions": [], "related_categories": []}]

            payload = build_search_payload(store, cards, "AUJ2001")

            self.assertEqual(payload["query"], "AUJ2001")
            self.assertEqual(payload["results"][0]["learning"]["summary"], "用于支撑")


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run tests to verify failure**

Run:

```powershell
python -m unittest tests.test_app_server -v
```

Expected: FAIL because `material_learning.app_server` does not exist.

- [ ] **Step 3: Implement API server**

Create `material_learning/app_server.py`:

```python
from __future__ import annotations

import argparse
import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .learning_content import card_for_category, load_learning_cards
from .store import MaterialStore


ROOT = Path(__file__).resolve().parent.parent
WEB_ROOT = ROOT / "web"
DATA_ROOT = ROOT / "data"
DB_PATH = DATA_ROOT / "material_learning.sqlite"
CARDS_PATH = DATA_ROOT / "learning_cards.json"


def build_search_payload(store: MaterialStore, cards: list[dict], query: str) -> dict:
    results = []
    for product in store.search(query):
        product["learning"] = card_for_category(cards, product.get("category", "其他"))
        product["documents"] = []
        results.append(product)
    return {"query": query, "results": results}


class MaterialLearningHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, store: MaterialStore, cards: list[dict], **kwargs):
        self.store = store
        self.cards = cards
        super().__init__(*args, directory=str(WEB_ROOT), **kwargs)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/search":
            query = parse_qs(parsed.query).get("q", [""])[0]
            return self._json(build_search_payload(self.store, self.cards, query))
        return super().do_GET()

    def _json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=8787, type=int)
    args = parser.parse_args()

    store = MaterialStore(DB_PATH)
    store.ensure_schema()
    cards = load_learning_cards(CARDS_PATH) if CARDS_PATH.exists() else []

    def factory(*handler_args, **handler_kwargs):
        return MaterialLearningHandler(*handler_args, store=store, cards=cards, **handler_kwargs)

    server = ThreadingHTTPServer((args.host, args.port), factory)
    print(f"Serving material learning assistant at http://{args.host}:{args.port}/")
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 4: Run API server tests**

Run:

```powershell
python -m unittest tests.test_app_server -v
```

Expected: PASS, 1 test.

- [ ] **Step 5: Commit API server**

Run:

```powershell
git add material_learning/app_server.py tests/test_app_server.py
git commit -m "feat: add local search api"
```

Expected: commit succeeds.

## Task 9: Refined Frontend UI

**Files:**
- Create: `web/index.html`
- Create: `web/app.css`
- Create: `web/app.js`

- [ ] **Step 1: Create HTML shell**

Create `web/index.html`:

```html
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>材料学习助手</title>
  <link rel="stylesheet" href="/app.css">
</head>
<body>
  <div class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <div class="brand-mark">▧</div>
        <div>
          <strong>材料学习助手</strong>
          <span>Material Workbench</span>
        </div>
      </div>
      <nav class="nav-list" aria-label="主导航">
        <button class="nav-item active" type="button"><span>⌕</span>查询</button>
        <button class="nav-item" type="button"><span>▤</span>产品库</button>
        <button class="nav-item" type="button"><span>◫</span>学习路径</button>
        <button class="nav-item" type="button"><span>□</span>资料库</button>
        <button class="nav-item" type="button"><span>◇</span>客户问答</button>
      </nav>
      <section class="progress-card">
        <div><strong>新人进度</strong><b>38%</b></div>
        <span class="progress-track"><span style="width:38%"></span></span>
        <p>今日：8 个待学型号；缺资料：17 个产品。</p>
      </section>
      <section class="category-list">
        <h2>高频分类</h2>
        <p><span>补强片</span><b>42</b></p>
        <p><span>覆盖膜</span><b>18</b></p>
        <p><span>纯胶膜</span><b>23</b></p>
        <p><span>基材/FCCL</span><b>31</b></p>
        <p><span>有沢</span><b>资料</b></p>
      </section>
    </aside>

    <main class="workspace">
      <header class="mobile-topbar">
        <strong>材料学习助手</strong>
        <button type="button" aria-label="菜单">☰</button>
      </header>

      <section class="command-bar">
        <label class="search-box">
          <span>⌕</span>
          <input id="searchInput" type="search" value="AUJ2001" aria-label="搜索内部编码、规格或供应商">
        </label>
        <select id="searchScope" aria-label="搜索范围">
          <option value="product">产品</option>
          <option value="document">资料</option>
        </select>
        <button id="searchButton" class="primary" type="button">查询</button>
        <button type="button">同步</button>
        <button type="button">导出</button>
      </section>

      <nav class="mobile-tabs" aria-label="移动端分段视图">
        <button class="active" data-tab="product" type="button">产品</button>
        <button data-tab="learning" type="button">学习</button>
        <button data-tab="documents" type="button">资料</button>
        <button data-tab="customers" type="button">客户</button>
      </nav>

      <section id="resultArea" class="result-area">
        <article class="panel product-card">
          <div class="panel-head">
            <div>
              <span class="meta">PRODUCT</span>
              <h1>等待查询</h1>
              <p>输入内部编码、型号、规格或资料关键词。</p>
            </div>
          </div>
        </article>
      </section>
    </main>
  </div>
  <script src="/app.js"></script>
</body>
</html>
```

- [ ] **Step 2: Create CSS**

Create `web/app.css`:

```css
:root {
  --bg: #f3f7f7;
  --sidebar: #eaf3f2;
  --surface: #ffffff;
  --surface-muted: #f5f8f8;
  --ink: #142629;
  --muted: #607174;
  --border: #d2e1e2;
  --accent: #087f8c;
  --accent-dark: #05616a;
  --accent-soft: #dff3f5;
  --warning-bg: #fff9eb;
  --warning-ink: #8a5b13;
  --error-bg: #fff5f4;
  --error-ink: #b42318;
  --shadow: 0 16px 38px rgb(20 45 50 / 0.08);
}

* { box-sizing: border-box; }

body {
  margin: 0;
  min-height: 100vh;
  background: var(--bg);
  color: var(--ink);
  font-family: "Microsoft YaHei", "Segoe UI", system-ui, sans-serif;
}

button, input, select { font: inherit; }
button { cursor: pointer; }

.app-shell {
  display: grid;
  grid-template-columns: 252px minmax(0, 1fr);
  min-height: 100vh;
}

.sidebar {
  border-right: 1px solid var(--border);
  background: var(--sidebar);
  padding: 16px;
}

.brand {
  display: flex;
  gap: 10px;
  align-items: center;
  margin-bottom: 14px;
}

.brand-mark {
  display: grid;
  place-items: center;
  width: 34px;
  height: 34px;
  border-radius: 8px;
  background: var(--accent);
  color: #fff;
  font-weight: 900;
}

.brand span {
  display: block;
  color: var(--muted);
  font-size: 12px;
}

.nav-list {
  display: grid;
  gap: 6px;
}

.nav-item {
  display: flex;
  gap: 8px;
  align-items: center;
  min-height: 38px;
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 0 10px;
  background: var(--surface);
  color: var(--ink);
}

.nav-item.active {
  border-color: var(--accent);
  background: var(--accent);
  color: #fff;
  font-weight: 800;
}

.progress-card,
.category-list,
.panel {
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--surface);
}

.progress-card {
  margin-top: 16px;
  padding: 12px;
}

.progress-card div,
.category-list p {
  display: flex;
  justify-content: space-between;
  gap: 10px;
}

.progress-card b {
  color: var(--accent-dark);
}

.progress-track {
  display: block;
  height: 7px;
  margin: 8px 0;
  overflow: hidden;
  border-radius: 999px;
  background: #e5eeee;
}

.progress-track span {
  display: block;
  height: 100%;
  background: var(--accent);
}

.progress-card p,
.category-list p {
  color: var(--muted);
  font-size: 12px;
}

.category-list {
  margin-top: 16px;
  padding: 12px;
}

.category-list h2 {
  margin: 0 0 8px;
  color: var(--muted);
  font-size: 12px;
}

.workspace {
  padding: 16px;
}

.mobile-topbar,
.mobile-tabs {
  display: none;
}

.command-bar {
  display: grid;
  grid-template-columns: minmax(280px, 1fr) 96px 110px auto auto;
  gap: 8px;
  align-items: center;
  margin-bottom: 12px;
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 8px;
  background: var(--surface);
  box-shadow: var(--shadow);
}

.search-box {
  display: flex;
  gap: 8px;
  align-items: center;
  height: 36px;
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 0 10px;
}

.search-box span {
  color: var(--accent);
  font-weight: 900;
}

.search-box input {
  width: 100%;
  border: 0;
  outline: 0;
}

.command-bar button,
.command-bar select,
.mobile-topbar button,
.mobile-tabs button {
  min-height: 36px;
  border: 1px solid var(--border);
  border-radius: 8px;
  background: var(--surface);
  color: var(--ink);
}

.command-bar .primary {
  border-color: var(--accent);
  background: var(--accent);
  color: #fff;
  font-weight: 900;
}

.result-area {
  display: grid;
  grid-template-columns: 1.05fr 1fr 330px;
  gap: 12px;
}

.panel {
  padding: 14px;
  box-shadow: var(--shadow);
}

.panel-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
}

.meta {
  color: var(--muted);
  font-size: 11px;
  font-weight: 900;
}

h1 {
  margin: 2px 0;
  font-size: 22px;
  line-height: 1.2;
}

.panel p {
  margin: 0;
  color: var(--muted);
  font-size: 13px;
}

.badge {
  display: inline-flex;
  border-radius: 999px;
  padding: 5px 9px;
  background: var(--accent-soft);
  color: var(--accent-dark);
  font-size: 12px;
  font-weight: 900;
}

.metric-grid,
.doc-grid,
.insight-grid {
  display: grid;
  gap: 8px;
}

.metric-grid {
  grid-template-columns: repeat(2, 1fr);
}

.metric,
.doc-tile {
  border-radius: 8px;
  padding: 8px;
  background: var(--surface-muted);
  font-size: 12px;
}

.doc-tile.ready {
  border: 1px solid #b8dadc;
  background: #f0fbfb;
}

.doc-tile.warning {
  border: 1px solid #f1d492;
  background: var(--warning-bg);
  color: var(--warning-ink);
}

.doc-tile.error {
  border: 1px solid #f0c4c0;
  background: var(--error-bg);
  color: var(--error-ink);
}

@media (max-width: 900px) {
  .app-shell {
    display: block;
  }

  .sidebar {
    display: none;
  }

  .workspace {
    padding: 12px;
  }

  .mobile-topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 10px;
  }

  .command-bar {
    grid-template-columns: 1fr;
  }

  .command-bar select,
  .command-bar button:not(.primary) {
    display: none;
  }

  .mobile-tabs {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 5px;
    margin-bottom: 10px;
  }

  .mobile-tabs .active {
    border-color: var(--accent);
    background: var(--accent);
    color: #fff;
    font-weight: 900;
  }

  .result-area {
    display: block;
  }

  .panel {
    margin-bottom: 10px;
  }
}
```

- [ ] **Step 3: Create JavaScript renderer**

Create `web/app.js`:

```javascript
const els = {
  input: document.querySelector("#searchInput"),
  button: document.querySelector("#searchButton"),
  resultArea: document.querySelector("#resultArea"),
};

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function renderEmpty(message) {
  els.resultArea.innerHTML = `
    <article class="panel product-card">
      <div class="panel-head">
        <div>
          <span class="meta">PRODUCT</span>
          <h1>没有结果</h1>
          <p>${escapeHtml(message)}</p>
        </div>
      </div>
    </article>
  `;
}

function metric(label, value) {
  return `<div class="metric"><span>${escapeHtml(label)}</span><br><b>${escapeHtml(value ?? "-")}</b></div>`;
}

function renderProduct(product) {
  const movement = product.movement || {};
  const learning = product.learning || {};
  els.resultArea.innerHTML = `
    <article class="panel product-card">
      <div class="panel-head">
        <div>
          <span class="meta">PRODUCT</span>
          <h1>${escapeHtml(product.internal_code)}</h1>
          <p>${escapeHtml(product.product_name)}</p>
        </div>
        <div>
          <span class="badge">${escapeHtml(product.category)}</span>
        </div>
      </div>
      <div class="metric-grid">
        ${metric("PI", product.pi_thickness)}
        ${metric("AD", product.ad_thickness)}
        ${metric("宽度", product.width)}
        ${metric("供应", product.supplier || "-")}
      </div>
      <p style="margin-top:10px">${escapeHtml(product.product_spec)}</p>
    </article>

    <article class="panel">
      <div class="panel-head"><strong>库存 / 出货</strong><span class="meta">${escapeHtml(movement.period || "")}</span></div>
      <div class="metric-grid">
        ${metric("上月", movement.opening_qty)}
        ${metric("进货", movement.in_qty)}
        ${metric("出货", movement.out_qty)}
        ${metric("结存", movement.closing_qty)}
      </div>
    </article>

    <article class="panel">
      <div class="panel-head"><strong>资料状态矩阵</strong><span class="meta">待索引</span></div>
      <div class="doc-grid">
        <div class="doc-tile warning"><b>! CTI</b><br><span>待确认</span></div>
        <div class="doc-tile error"><b>× 客户版</b><br><span>未标记</span></div>
      </div>
    </article>

    <article class="panel">
      <strong>▣ 学习解释</strong>
      <p>${escapeHtml(learning.summary || "暂无学习卡片。")}</p>
    </article>

    <article class="panel">
      <strong>◇ 销售话术</strong>
      <p>${escapeHtml(learning.sales_talk || "先确认客户用途、规格参数和资料要求。")}</p>
    </article>

    <article class="panel">
      <strong>▲ 下一步</strong>
      <p>补齐资料状态，学习同系列产品差异。</p>
    </article>
  `;
}

async function search() {
  const query = els.input.value.trim();
  if (!query) {
    renderEmpty("请输入内部编码、型号、规格或资料关键词。");
    return;
  }
  els.button.disabled = true;
  try {
    const response = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
    const payload = await response.json();
    if (!payload.results || !payload.results.length) {
      renderEmpty(`没有找到：${query}`);
      return;
    }
    renderProduct(payload.results[0]);
  } catch (error) {
    renderEmpty(error.message);
  } finally {
    els.button.disabled = false;
  }
}

els.button.addEventListener("click", search);
els.input.addEventListener("keydown", (event) => {
  if (event.key === "Enter") search();
});
```

- [ ] **Step 4: Manually run server and inspect UI**

Run:

```powershell
python -m material_learning.app_server --host 127.0.0.1 --port 8787
```

Expected: terminal prints `Serving material learning assistant at http://127.0.0.1:8787/`.

Open `http://127.0.0.1:8787/` and verify:

- Desktop shows sidebar, command bar, and dense workbench.
- At browser width below 900px, sidebar hides and segmented tabs show.
- Text does not overflow controls.

- [ ] **Step 5: Commit frontend**

Run:

```powershell
git add web/index.html web/app.css web/app.js
git commit -m "feat: add material workbench frontend"
```

Expected: commit succeeds.

## Task 10: Import Command And End-To-End Verification

**Files:**
- Modify: `material_learning/app_server.py`
- Modify: `README.md`

- [ ] **Step 1: Add command-line import option**

Modify `material_learning/app_server.py` so the imports include:

```python
from .inventory_importer import import_inventory
```

Modify the `main()` parser section to include:

```python
parser.add_argument("--import-inventory", type=Path, default=None)
```

After `store.ensure_schema()`, add:

```python
if args.import_inventory:
    imported = import_inventory(args.import_inventory)
    store.save_products(imported.products)
    store.save_movements(imported.movements)
    print(f"Imported {len(imported.products)} products from {args.import_inventory}")
```

- [ ] **Step 2: Update README import instructions**

Append to `README.md`:

```markdown
## Import Inventory

```powershell
python -m material_learning.app_server --import-inventory "C:\Users\Administrator\Desktop\产品进出存2026年6月份.xlsx" --host 127.0.0.1 --port 8787
```

After the server starts, search `AUJ2001` or another internal product code from the workbook.
```

- [ ] **Step 3: Run all tests**

Run:

```powershell
python -m unittest discover -s tests -v
```

Expected: all tests pass.

- [ ] **Step 4: Run end-to-end import smoke test**

Run:

```powershell
python -m material_learning.app_server --import-inventory "C:\Users\Administrator\Desktop\产品进出存2026年6月份.xlsx" --host 127.0.0.1 --port 8787
```

Expected:

- Terminal prints imported product count.
- Server starts at `http://127.0.0.1:8787/`.
- Searching `AUJ2001` returns product identity and movement data.

- [ ] **Step 5: Commit verification wiring**

Run:

```powershell
git add material_learning/app_server.py README.md
git commit -m "feat: wire inventory import into app server"
```

Expected: commit succeeds.

## Task 11: Document Persistence And Customer-Ready Marking

**Files:**
- Modify: `material_learning/store.py`
- Modify: `material_learning/app_server.py`
- Modify: `web/app.js`
- Create: `tests/test_document_status.py`

- [ ] **Step 1: Write failing document status tests**

Create `tests/test_document_status.py`:

```python
import tempfile
import unittest
from pathlib import Path

from material_learning.store import MaterialStore


class DocumentStatusTest(unittest.TestCase):
    def test_save_documents_and_mark_customer_ready(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_documents(
                [
                    {
                        "file_path": str(Path(tmp) / "OKT-PI8025 MSDS.pdf"),
                        "file_name": "OKT-PI8025 MSDS.pdf",
                        "document_type": "MSDS",
                        "report_date": "2026",
                        "status": "ready",
                        "customer_ready": "false",
                    }
                ]
            )

            docs = store.documents_for_query("MSDS")
            store.set_document_customer_ready(docs[0]["document_id"], True)
            updated = store.documents_for_query("MSDS")

            self.assertEqual(updated[0]["customer_ready"], "true")
```

- [ ] **Step 2: Run test to verify failure**

Run:

```powershell
python -m unittest tests.test_document_status -v
```

Expected: FAIL because `MaterialStore` has no document methods.

- [ ] **Step 3: Add document table and methods**

Modify `material_learning/store.py`.

Add this SQL inside `ensure_schema()` after the `product_movements` table:

```python
                CREATE TABLE IF NOT EXISTS documents (
                    document_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_path TEXT NOT NULL UNIQUE,
                    file_name TEXT NOT NULL,
                    document_type TEXT NOT NULL,
                    report_date TEXT NOT NULL,
                    status TEXT NOT NULL,
                    customer_ready TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_documents_type ON documents(document_type);
                CREATE INDEX IF NOT EXISTS idx_documents_name ON documents(file_name);
```

Add these methods to `MaterialStore`:

```python
    def save_documents(self, documents: list[dict]) -> None:
        with self._connect() as conn:
            conn.executemany(
                """
                INSERT INTO documents (
                    file_path, file_name, document_type, report_date, status, customer_ready
                ) VALUES (
                    :file_path, :file_name, :document_type, :report_date, :status, :customer_ready
                )
                ON CONFLICT(file_path) DO UPDATE SET
                    file_name=excluded.file_name,
                    document_type=excluded.document_type,
                    report_date=excluded.report_date,
                    status=excluded.status,
                    customer_ready=excluded.customer_ready
                """,
                documents,
            )

    def documents_for_query(self, query: str, limit: int = 20) -> list[dict]:
        text = f"%{str(query or '').strip()}%"
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT document_id, file_path, file_name, document_type, report_date, status, customer_ready
                FROM documents
                WHERE file_name LIKE ? OR document_type LIKE ?
                ORDER BY document_type, file_name
                LIMIT ?
                """,
                (text, text, limit),
            ).fetchall()
        return [dict(row) for row in rows]

    def set_document_customer_ready(self, document_id: int, ready: bool) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE documents SET customer_ready = ? WHERE document_id = ?",
                ("true" if ready else "false", int(document_id)),
            )
```

- [ ] **Step 4: Run document status tests**

Run:

```powershell
python -m unittest tests.test_document_status -v
```

Expected: PASS, 1 test.

- [ ] **Step 5: Add document APIs**

Modify `material_learning/app_server.py`.

Add imports:

```python
from .document_indexer import scan_documents
```

Add parser option:

```python
parser.add_argument("--import-documents", type=Path, default=None)
```

After inventory import handling, add:

```python
if args.import_documents:
    documents = scan_documents(args.import_documents)
    store.save_documents(documents)
    print(f"Imported {len(documents)} documents from {args.import_documents}")
```

In `build_search_payload()`, replace:

```python
        product["documents"] = []
```

with:

```python
        product["documents"] = store.documents_for_query(product.get("product_name", ""))[:6]
        if not product["documents"]:
            product["documents"] = store.documents_for_query(product.get("category", ""))[:6]
```

In `MaterialLearningHandler`, add this branch before `/api/search`:

```python
        if parsed.path == "/api/documents":
            query = parse_qs(parsed.query).get("q", [""])[0]
            return self._json({"documents": self.store.documents_for_query(query)})
```

Add this branch to `do_GET()` before falling back to static files:

```python
        if parsed.path == "/api/mark-document-ready":
            params = parse_qs(parsed.query)
            document_id = int(params.get("id", ["0"])[0])
            ready = params.get("ready", ["false"])[0] == "true"
            self.store.set_document_customer_ready(document_id, ready)
            return self._json({"ok": True, "document_id": document_id, "customer_ready": "true" if ready else "false"})
```

- [ ] **Step 6: Render real document status in frontend**

Modify the document panel portion of `renderProduct(product)` in `web/app.js`.

Before `els.resultArea.innerHTML =`, add:

```javascript
  const documents = product.documents || [];
  const documentTiles = documents.length
    ? documents.map((doc) => {
        const tone = doc.customer_ready === "true" ? "ready" : (doc.status === "ready" ? "warning" : "error");
        const label = doc.customer_ready === "true" ? "客户可发" : (doc.status === "ready" ? "待标记" : "需确认");
        return `<div class="doc-tile ${tone}"><b>${escapeHtml(doc.document_type)}</b><br><span>${escapeHtml(label)}</span></div>`;
      }).join("")
    : `<div class="doc-tile error"><b>× 资料</b><br><span>未关联</span></div>`;
```

Replace the static document grid:

```javascript
      <div class="doc-grid">
        <div class="doc-tile warning"><b>! CTI</b><br><span>待确认</span></div>
        <div class="doc-tile error"><b>× 客户版</b><br><span>未标记</span></div>
      </div>
```

with:

```javascript
      <div class="doc-grid">${documentTiles}</div>
```

- [ ] **Step 7: Run all tests**

Run:

```powershell
python -m unittest discover -s tests -v
```

Expected: all tests pass.

- [ ] **Step 8: Commit document status flow**

Run:

```powershell
git add material_learning/store.py material_learning/app_server.py web/app.js tests/test_document_status.py
git commit -m "feat: persist document readiness status"
```

Expected: commit succeeds.

## Self-Review

Spec coverage:

- Independent app: covered by Task 1 project skeleton and Task 8 server.
- Dense desktop workbench: covered by Task 9 CSS and HTML.
- Mobile segmented tabs: covered by Task 9 CSS and HTML.
- Product code search: covered by Tasks 5 and 8.
- Inventory movement: covered by Tasks 4, 5, and 10.
- Spec parsing: covered by Task 3.
- Learning cards: covered by Tasks 1 and 7.
- Document status model: covered by Tasks 6, 9, and 11.
- Customer-ready document marking: covered by Task 11 through `set_document_customer_ready()` and `/api/mark-document-ready`.

Completeness scan:

- The plan contains concrete implementation steps, code snippets, commands, and expected results for every task.

Type consistency:

- `internal_code`, `product_name`, `product_spec`, `category`, `supplier`, `unit`, `pi_thickness`, `ad_thickness`, `width`, and `movement` are used consistently across importer, store, API, and frontend.
