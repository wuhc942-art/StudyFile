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
                        [
                            "原产品名称",
                            "原规格",
                            "新产品名称",
                            "新规格",
                            "产品编码",
                            "产品名称",
                            "产品规格",
                            "单位",
                            "上  月  结  存",
                            "本  月  进  货",
                            "本  月  出  货",
                            "本  月  结  存",
                        ],
                        [
                            "OKT-PI2025(U)",
                            "OKT-PI2025(U)",
                            "KTS-PI2025UIP1-2",
                            "宇部补强，PI=2mil,AD=25um,W250mm",
                            "AUJ2001",
                            "KTS-PI2025UIH1-2",
                            "宇部补强，PI=2mil,AD=25um,W250mm",
                            "㎡",
                            125,
                            436,
                            373.5,
                            187.5,
                        ],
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

