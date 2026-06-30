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
                    escaped = (
                        str(value)
                        .replace("&", "&amp;")
                        .replace("<", "&lt;")
                        .replace(">", "&gt;")
                    )
                    cell_xml.append(
                        f'<c r="{ref}" t="inlineStr"><is><t>{escaped}</t></is></c>'
                    )
            cells.append(f'<row r="{row_idx}">{"".join(cell_xml)}</row>')
        sheet_entries.append(
            (
                f"xl/worksheets/sheet{idx}.xml",
                '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                f'<sheetData>{"".join(cells)}</sheetData></worksheet>',
            )
        )
        workbook_sheets.append(
            f'<sheet name="{name}" sheetId="{idx}" r:id="rId{idx}"/>'
        )
        rels.append(
            f'<Relationship Id="rId{idx}" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
            f'Target="worksheets/sheet{idx}.xml"/>'
        )
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr(
            "[Content_Types].xml",
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"></Types>',
        )
        archive.writestr(
            "xl/workbook.xml",
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            f'<sheets>{"".join(workbook_sheets)}</sheets></workbook>',
        )
        archive.writestr(
            "xl/_rels/workbook.xml.rels",
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            f'{"".join(rels)}</Relationships>',
        )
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

