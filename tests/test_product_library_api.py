import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.request import HTTPError, urlopen

from material_learning.app_server import build_learning_summary, build_product_payload, build_products_payload
from material_learning.app_server import MaterialLearningHandler
from material_learning.store import MaterialStore
from tests.test_store import PRODUCT


class ProductLibraryApiTest(unittest.TestCase):
    def get_json(self, store: MaterialStore, path: str) -> tuple[int, dict]:
        def factory(*handler_args, **handler_kwargs):
            return MaterialLearningHandler(*handler_args, store=store, cards=[], **handler_kwargs)

        server = ThreadingHTTPServer(("127.0.0.1", 0), factory)
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            with urlopen(f"http://127.0.0.1:{server.server_port}{path}", timeout=5) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)

    def get_json_error(self, store: MaterialStore, path: str) -> tuple[int, dict]:
        def factory(*handler_args, **handler_kwargs):
            return MaterialLearningHandler(*handler_args, store=store, cards=[], **handler_kwargs)

        server = ThreadingHTTPServer(("127.0.0.1", 0), factory)
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            with self.assertRaises(HTTPError) as raised:
                urlopen(f"http://127.0.0.1:{server.server_port}{path}", timeout=5)
            error = raised.exception
            try:
                return error.code, json.loads(error.read().decode("utf-8"))
            finally:
                error.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)

    def test_build_products_payload_returns_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_products([PRODUCT])

            payload = build_products_payload(store, {"q": ["AUJ"]})

            self.assertEqual(payload["products"][0]["internal_code"], "AUJ2001")

    def test_build_product_payload_returns_search_shape_for_exact_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_products([PRODUCT])

            payload = build_product_payload(store, [], "AUJ2001")

            self.assertEqual(payload["product"]["internal_code"], "AUJ2001")

    def test_build_learning_summary_counts_states(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            other = dict(PRODUCT, internal_code="BUJ3001", product_name="KTS-OTHER")
            store.save_products([PRODUCT, other])
            store.set_learning_status("BUJ3001", "mastered")

            payload = build_learning_summary(store)

            self.assertEqual(payload["counts"]["new"], 1)
            self.assertEqual(payload["counts"]["mastered"], 1)
            self.assertEqual(payload["queue"][0]["internal_code"], "AUJ2001")

    def test_products_route_returns_product_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_products([PRODUCT])

            status, body = self.get_json(store, "/api/products?q=AUJ&limit=10")

            self.assertEqual(status, 200)
            self.assertEqual(body["products"][0]["internal_code"], "AUJ2001")
            self.assertEqual(body["products"][0]["learning_status"]["status"], "new")

    def test_product_route_returns_exact_product_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_products([PRODUCT])

            status, body = self.get_json(store, "/api/product?code=AUJ2001")

            self.assertEqual(status, 200)
            self.assertEqual(body["query"], "AUJ2001")
            self.assertEqual(body["product"]["internal_code"], "AUJ2001")

    def test_learning_summary_route_returns_counts_and_queue(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            other = dict(PRODUCT, internal_code="BUJ3001", product_name="KTS-OTHER")
            store.save_products([PRODUCT, other])
            store.set_learning_status("BUJ3001", "mastered")

            status, body = self.get_json(store, "/api/learning-summary")

            self.assertEqual(status, 200)
            self.assertEqual(body["counts"]["new"], 1)
            self.assertEqual(body["counts"]["mastered"], 1)
            self.assertEqual(body["queue"][0]["internal_code"], "AUJ2001")

    def test_documents_route_returns_document_matches(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_documents(
                [
                    {
                        "file_path": str(Path(tmp) / "AUJ2001 MSDS.pdf"),
                        "file_name": "AUJ2001 MSDS.pdf",
                        "document_type": "MSDS",
                        "report_date": "2026",
                        "status": "ready",
                        "customer_ready": "false",
                    }
                ]
            )

            status, body = self.get_json(store, "/api/documents?q=AUJ2001")

            self.assertEqual(status, 200)
            self.assertEqual(body["documents"][0]["document_type"], "MSDS")

    def test_set_learning_status_route_returns_json_error_for_invalid_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()

            status, body = self.get_json_error(
                store,
                "/api/set-learning-status?code=AUJ2001&status=done-ish",
            )

            self.assertEqual(status, 400)
            self.assertFalse(body["ok"])
            self.assertIn("Invalid learning status", body["error"])


if __name__ == "__main__":
    unittest.main()
