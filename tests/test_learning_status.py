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


if __name__ == "__main__":
    unittest.main()
