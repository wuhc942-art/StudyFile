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
            result[name] = target.lstrip("/") if target.startswith("/") else "xl/" + target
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
                idx = _column_index(cell.attrib.get("r", "A1"))
                while len(values) <= idx:
                    values.append("")
                values[idx] = _cell_value(cell, shared_strings)
            rows.append(values)
        return rows

