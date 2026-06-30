import tempfile
import sqlite3
import threading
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

    def test_repeated_learning_status_updates_increment_review_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()

            store.set_learning_status("AUJ2001", "learning")
            store.set_learning_status("AUJ2001", "reviewing")
            status = store.set_learning_status("AUJ2001", "mastered")

            self.assertEqual(status["status"], "mastered")
            self.assertEqual(status["review_count"], 3)

    def test_parallel_learning_status_updates_do_not_drop_review_count(self):
        class RacingConnection(sqlite3.Connection):
            barrier = threading.Barrier(2)

            def execute(self, sql, parameters=(), /):
                cursor = super().execute(sql, parameters)
                if "SELECT review_count FROM learning_status" in sql:
                    self.barrier.wait(timeout=5)
                return cursor

        class RacingStore(MaterialStore):
            def _connect(self) -> sqlite3.Connection:
                self.path.parent.mkdir(parents=True, exist_ok=True)
                conn = sqlite3.connect(self.path, factory=RacingConnection)
                conn.row_factory = sqlite3.Row
                return conn

        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.set_learning_status("AUJ2001", "learning")
            racing_store = RacingStore(store.path)
            errors = []

            def update_status(status):
                try:
                    racing_store.set_learning_status("AUJ2001", status)
                except Exception as error:
                    errors.append(error)

            threads = [
                threading.Thread(target=update_status, args=("reviewing",)),
                threading.Thread(target=update_status, args=("mastered",)),
            ]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(timeout=5)

            self.assertEqual(errors, [])
            self.assertEqual(store.learning_status_for_code("AUJ2001")["review_count"], 3)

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


if __name__ == "__main__":
    unittest.main()
