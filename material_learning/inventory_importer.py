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

