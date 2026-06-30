import tempfile
import unittest
from pathlib import Path

from material_learning.app_server import build_open_document_payload
from material_learning.store import MaterialStore


class DocumentActionsTest(unittest.TestCase):
    def test_build_open_document_payload_returns_existing_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "OKT-PI8025 MSDS.pdf"
            path.write_bytes(b"pdf")
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_documents(
                [
                    {
                        "file_path": str(path),
                        "file_name": path.name,
                        "document_type": "MSDS",
                        "report_date": "2026",
                        "status": "ready",
                        "customer_ready": "false",
                    }
                ]
            )

            payload = build_open_document_payload(store, 1, open_file=False)

            self.assertTrue(payload["ok"])
            self.assertEqual(payload["file_path"], str(path))

    def test_build_open_document_payload_reports_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "missing.pdf"
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_documents(
                [
                    {
                        "file_path": str(path),
                        "file_name": path.name,
                        "document_type": "MSDS",
                        "report_date": "2026",
                        "status": "ready",
                        "customer_ready": "false",
                    }
                ]
            )

            payload = build_open_document_payload(store, 1, open_file=False)

            self.assertFalse(payload["ok"])
            self.assertIn("not found", payload["error"])


if __name__ == "__main__":
    unittest.main()
