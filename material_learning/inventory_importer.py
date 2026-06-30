from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

from .spec_parser import derive_category, parse_spec
from .xlsx_reader import read_sheet_rows, sheet_paths


MONTHLY_SHEET = "进出存月报表"
PRODUCT_CODE_SHEET = "Sheet1"
REQUIRED_MONTHLY_COLUMNS = [
    "产品编码",
    "产品名称",
    "产品规格",
    "上月结存",
    "本月进货",
    "本月出货",
    "本月结存",
]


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


def period_from_workbook_name(name: str) -> str:
    text = Path(name).stem
    match = re.search(r"(20\d{2})\D{0,6}(\d{1,2})\D{0,4}", text)
    if match:
        year = int(match.group(1))
        month = int(match.group(2))
        if 1 <= month <= 12:
            return f"{year:04d}-{month:02d}"
    return text


def _find_header(rows: list[list[str]]) -> tuple[int, dict[str, int]]:
    for idx, row in enumerate(rows[:40]):
        headers = {_norm(value): col for col, value in enumerate(row) if _norm(value)}
        if "产品编码" in headers and "产品名称" in headers and "产品规格" in headers:
            return idx, headers
    raise ValueError("No product header row found in 进出存月报表")


def _find_product_code_header(rows: list[list[str]]) -> tuple[int, dict[str, int]]:
    for idx, row in enumerate(rows[:40]):
        headers = {_norm(value): col for col, value in enumerate(row) if _norm(value)}
        if "内部编码" in headers:
            return idx, headers
    raise ValueError("No internal product code header row found")


def _require_columns(headers: dict[str, int], names: list[str]) -> None:
    missing = [name for name in names if _norm(name) not in headers]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")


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
    _require_columns(headers, REQUIRED_MONTHLY_COLUMNS)
    products: list[dict] = []
    movements: list[dict] = []
    seen: set[str] = set()

    for row in rows[header_idx + 1 :]:
        code = _cell(row, headers, "产品编码")
        if not code:
            continue
        if code in seen:
            raise ValueError(f"Duplicate product code: {code}")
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
                "period": period_from_workbook_name(workbook.name),
                "opening_qty": _number(_cell(row, headers, "上月结存")),
                "in_qty": _number(_cell(row, headers, "本月进货")),
                "out_qty": _number(_cell(row, headers, "本月出货")),
                "closing_qty": _number(_cell(row, headers, "本月结存")),
                "safety_stock": _number(_cell(row, headers, "安全库存")),
                "warning": _cell(row, headers, "警告"),
            }
        )
    return InventoryImport(products=products, movements=movements)


def _header_index(headers: dict[str, int], aliases: list[str], fallback: int | None = None) -> int | None:
    for alias in aliases:
        idx = headers.get(_norm(alias))
        if idx is not None:
            return idx
    return fallback


def _row_value(row: list[str], idx: int | None) -> str:
    if idx is None or idx >= len(row):
        return ""
    return str(row[idx] or "").strip()


def import_product_code_workbook(path: Path | str) -> InventoryImport:
    workbook = Path(path)
    sheets = sheet_paths(workbook)
    sheet_name = PRODUCT_CODE_SHEET if PRODUCT_CODE_SHEET in sheets else next(iter(sheets))
    rows = read_sheet_rows(workbook, sheet_name)
    header_idx, headers = _find_product_code_header(rows)
    code_idx = headers["内部编码"]
    name_idx = _header_index(headers, ["产品名称", "品名"], code_idx + 1)
    spec_idx = _header_index(headers, ["产品规格", "规格"], code_idx + 2)
    unit_idx = _header_index(headers, ["单位"], code_idx + 3)
    category_idx = _header_index(headers, ["产品别", "分类"], code_idx + 5)

    products: list[dict] = []
    seen: set[str] = set()
    for row in rows[header_idx + 1 :]:
        code = _row_value(row, code_idx)
        if not code:
            continue
        if code in seen:
            raise ValueError(f"Duplicate product code: {code}")
        seen.add(code)
        name = _row_value(row, name_idx)
        spec = _row_value(row, spec_idx)
        facts = parse_spec(spec)
        derived_category = derive_category(name, spec)
        category = derived_category if derived_category != "其他" else _row_value(row, category_idx) or derived_category
        products.append(
            {
                "internal_code": code,
                "product_name": name,
                "product_spec": spec,
                "category": category,
                "supplier": facts["supplier"],
                "unit": _row_value(row, unit_idx),
                "source_workbook": str(workbook),
                "source_sheet": sheet_name,
                "pi_thickness": facts["pi_thickness"],
                "ad_thickness": facts["ad_thickness"],
                "width": facts["width"],
            }
        )
    return InventoryImport(products=products, movements=[])
