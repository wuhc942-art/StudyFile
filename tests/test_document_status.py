import tempfile
import unittest
from pathlib import Path

from material_learning.store import MaterialStore


class DocumentStatusTest(unittest.TestCase):
    def test_save_documents_and_mark_customer_ready(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_documents(
                [
                    {
                        "file_path": str(Path(tmp) / "OKT-PI8025 MSDS.pdf"),
                        "file_name": "OKT-PI8025 MSDS.pdf",
                        "document_type": "MSDS",
                        "report_date": "2026",
                        "status": "ready",
                        "customer_ready": "false",
                    }
                ]
            )

            docs = store.documents_for_query("MSDS")
            store.set_document_customer_ready(docs[0]["document_id"], True)
            updated = store.documents_for_query("MSDS")

            self.assertEqual(updated[0]["customer_ready"], "true")

    def test_reimport_does_not_reset_customer_ready(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            doc = {
                "file_path": str(Path(tmp) / "OKT-PI8025 MSDS.pdf"),
                "file_name": "OKT-PI8025 MSDS.pdf",
                "document_type": "MSDS",
                "report_date": "2026",
                "status": "ready",
                "customer_ready": "false",
            }
            store.save_documents([doc])
            store.set_document_customer_ready(1, True)
            store.save_documents([doc])

            updated = store.documents_for_query("MSDS")

            self.assertEqual(updated[0]["customer_ready"], "true")


if __name__ == "__main__":
    unittest.main()
