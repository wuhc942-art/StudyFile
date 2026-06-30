import tempfile
import unittest
from pathlib import Path

from material_learning.store import MaterialStore


PRODUCT = {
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


class StoreTest(unittest.TestCase):
    def test_save_and_search_product(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_products([PRODUCT])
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
            store.save_products([PRODUCT])

            result = store.search("W250")

            self.assertEqual([row["internal_code"] for row in result], ["AUJ2001"])


if __name__ == "__main__":
    unittest.main()
