import tempfile
import unittest
from pathlib import Path

from material_learning.app_server import build_search_payload
from material_learning.store import MaterialStore


class AppServerTest(unittest.TestCase):
    def test_build_search_payload_includes_learning_card(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_products(
                [
                    {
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
                ]
            )
            cards = [
                {
                    "category": "补强片",
                    "summary": "用于支撑",
                    "key_parameters": [],
                    "sales_talk": "确认用途",
                    "common_questions": [],
                    "related_categories": [],
                }
            ]

            payload = build_search_payload(store, cards, "AUJ2001")

            self.assertEqual(payload["query"], "AUJ2001")
            self.assertEqual(payload["results"][0]["learning"]["summary"], "用于支撑")

    def test_build_search_payload_includes_document_matches(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_documents(
                [
                    {
                        "file_path": str(Path(tmp) / "AriFile.rar"),
                        "file_name": "AriFile.rar",
                        "document_type": "ARCHIVE",
                        "report_date": "",
                        "status": "needs_extraction",
                        "customer_ready": "false",
                    }
                ]
            )

            payload = build_search_payload(store, [], "ARCHIVE")

            self.assertEqual(payload["documents"][0]["document_type"], "ARCHIVE")


if __name__ == "__main__":
    unittest.main()
