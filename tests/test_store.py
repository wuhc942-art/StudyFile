import tempfile
import unittest
from contextlib import closing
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

    def test_movements_keep_separate_periods(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_products([PRODUCT])
            store.save_movements(
                [
                    {
                        "internal_code": "AUJ2001",
                        "period": "2026-06",
                        "opening_qty": 1,
                        "in_qty": 2,
                        "out_qty": 3,
                        "closing_qty": 4,
                        "safety_stock": 0,
                        "warning": "",
                    },
                    {
                        "internal_code": "AUJ2001",
                        "period": "2026-07",
                        "opening_qty": 4,
                        "in_qty": 5,
                        "out_qty": 6,
                        "closing_qty": 7,
                        "safety_stock": 0,
                        "warning": "",
                    },
                ]
            )

            result = store.search("AUJ2001")

            self.assertEqual(result[0]["movement"]["period"], "2026-07")
            self.assertEqual(len(store.movements_for_code("AUJ2001")), 2)

    def test_search_uses_latest_normalized_month(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_products([PRODUCT])
            store.save_movements(
                [
                    {
                        "internal_code": "AUJ2001",
                        "period": "2026-06",
                        "opening_qty": 1,
                        "in_qty": 2,
                        "out_qty": 3,
                        "closing_qty": 6,
                        "safety_stock": 0,
                        "warning": "",
                    },
                    {
                        "internal_code": "AUJ2001",
                        "period": "2026-10",
                        "opening_qty": 7,
                        "in_qty": 8,
                        "out_qty": 9,
                        "closing_qty": 10,
                        "safety_stock": 0,
                        "warning": "",
                    },
                ]
            )

            result = store.search("AUJ2001")

            self.assertEqual(result[0]["movement"]["period"], "2026-10")
            self.assertEqual(result[0]["movement"]["closing_qty"], 10)

    def test_ensure_schema_migrates_single_period_movement_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "app.sqlite"
            store = MaterialStore(db_path)
            with closing(store._connect()) as conn:
                conn.executescript(
                    """
                    CREATE TABLE product_movements (
                        internal_code TEXT PRIMARY KEY,
                        period TEXT NOT NULL,
                        opening_qty REAL NOT NULL,
                        in_qty REAL NOT NULL,
                        out_qty REAL NOT NULL,
                        closing_qty REAL NOT NULL,
                        safety_stock REAL NOT NULL,
                        warning TEXT NOT NULL
                    );
                    INSERT INTO product_movements VALUES ('AUJ2001', '2026-06', 1, 2, 3, 4, 0, '');
                    """
                )

            store.ensure_schema()
            store.save_movements(
                [
                    {
                        "internal_code": "AUJ2001",
                        "period": "2026-07",
                        "opening_qty": 4,
                        "in_qty": 5,
                        "out_qty": 6,
                        "closing_qty": 7,
                        "safety_stock": 0,
                        "warning": "",
                    }
                ]
            )

            self.assertEqual(len(store.movements_for_code("AUJ2001")), 2)


if __name__ == "__main__":
    unittest.main()
