import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

from material_learning.app_server import (
    MaterialLearningHandler,
    build_advice_payload,
    build_advice_presets_payload,
)
from material_learning.store import MaterialStore


class AdvisorApiTest(unittest.TestCase):
    def get_json(self, store, path):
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

    def test_build_advice_payload(self):
        payload = build_advice_payload(
            "\u5ba2\u6237\u8bf4\u8fde\u63a5\u5668\u4f4d\u7f6e\u8865\u5f3a\u8131\u843d"
        )

        self.assertEqual(payload["advice"]["primary_family"], "PI\u8865\u5f3a / Stiffener")

    def test_advice_payload_includes_evidence_when_profiles_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            source_doc = {
                "file_path": str(Path(tmp) / "OKT-PI7025.pdf"),
                "file_name": "OKT-PI7025.pdf",
                "supplier": "OKT/KTS",
                "material_family": "PI\u8865\u5f3a / Stiffener",
                "document_type": "TDS",
                "status": "indexed",
            }
            profile = {
                "supplier": "OKT/KTS",
                "material_family": "PI\u8865\u5f3a / Stiffener",
                "material_name": "OKT-PI7025",
                "series": "OKT-PI",
                "application_summary": "",
                "source_paths": [source_doc["file_path"]],
                "review_status": "unreviewed",
            }
            store.save_source_documents([source_doc])
            store.save_material_profiles([profile])

            payload = build_advice_payload("\u5ba2\u6237\u8bf4\u8865\u5f3a\u8131\u843d", store=store)

            self.assertEqual(
                payload["advice"]["evidence_profiles"][0]["material_name"], "OKT-PI7025"
            )

    def test_advice_route_returns_recommendation(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()

            status, body = self.get_json(
                store,
                f"/api/advice?q={quote('\u5ba2\u6237\u8bf4\u8fde\u63a5\u5668\u4f4d\u7f6e\u8865\u5f3a\u8131\u843d')}",
            )

            self.assertEqual(status, 200)
            self.assertEqual(body["advice"]["primary_family"], "PI\u8865\u5f3a / Stiffener")

    def test_advice_presets_route(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()

            status, body = self.get_json(store, "/api/advice-presets")

            self.assertEqual(status, 200)
            self.assertIn("\u52a8\u6001\u5f2f\u6298", body["presets"]["intents"])

    def test_empty_advice_is_helpful(self):
        payload = build_advice_payload("")

        self.assertEqual(payload["advice"]["primary_family"], "\u5f85\u5224\u65ad")
        self.assertIn("\u63cf\u8ff0\u5ba2\u6237\u5e94\u7528", payload["advice"]["why"])


if __name__ == "__main__":
    unittest.main()
