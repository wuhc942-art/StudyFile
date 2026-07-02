import tempfile
import unittest
from pathlib import Path

from material_learning.app_server import (
    build_material_profile_payload,
    build_material_profiles_payload,
    seed_missing_parameters_for_store,
)
from material_learning.knowledge import import_knowledge_documents
from material_learning.store import MaterialStore
from tests.test_knowledge_store import SOURCE_DOC, a23f_profile


class KnowledgeApiTest(unittest.TestCase):
    def test_import_knowledge_documents_creates_seed_profiles(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            knowledge_dir = root / "有沢资料"
            knowledge_dir.mkdir()
            document_path = knowledge_dir / "LOW DK 纯胶膜使用说明书--A23F.pdf"
            document_path.write_bytes(b"pdf")

            imported = import_knowledge_documents(root)

            self.assertEqual(len(imported["documents"]), 1)
            self.assertEqual(imported["profiles"][0]["material_family"], "纯胶 / Bonding Sheet")

    def test_import_knowledge_documents_skips_evidence_files_without_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            knowledge_dir = root / "adhesive"
            knowledge_dir.mkdir()
            document_path = knowledge_dir / "SGS RoHS report.pdf"
            document_path.write_bytes(b"pdf")

            imported = import_knowledge_documents(root)

            self.assertEqual(len(imported["documents"]), 1)
            self.assertEqual(imported["profiles"], [])

    def test_import_knowledge_documents_skips_standards_codes_without_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            knowledge_dir = root / "stiffener"
            knowledge_dir.mkdir()
            (knowledge_dir / "PI补强 阻燃报告-垂直燃烧-GBT2048-2021.pdf").write_bytes(b"pdf")
            (knowledge_dir / "IEC62321测试报告.pdf").write_bytes(b"pdf")

            imported = import_knowledge_documents(root)

            self.assertEqual(len(imported["documents"]), 2)
            self.assertEqual(imported["profiles"], [])

    def test_import_knowledge_documents_keeps_intro_with_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            knowledge_dir = root / "adhesive"
            knowledge_dir.mkdir()
            document_path = knowledge_dir / "A23F介绍.pdf"
            document_path.write_bytes(b"pdf")

            imported = import_knowledge_documents(root)

            self.assertEqual(len(imported["documents"]), 1)
            self.assertEqual(imported["profiles"][0]["material_name"], "A23F")

    def test_import_knowledge_documents_raises_for_missing_root(self):
        with self.assertRaises(FileNotFoundError):
            import_knowledge_documents("__definitely_missing_knowledge_dir__")

    def test_material_profiles_payload_filters_family(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            source_doc = {
                "file_path": str(Path(tmp) / "有沢资料" / "LOW DK 纯胶膜使用说明书--A23F.pdf"),
                "file_name": "LOW DK 纯胶膜使用说明书--A23F.pdf",
                "supplier": "有沢 / Arisawa",
                "material_family": "纯胶 / Bonding Sheet",
                "document_type": "INTRO",
                "status": "indexed",
            }
            profile = {
                "supplier": "有沢 / Arisawa",
                "material_family": "纯胶 / Bonding Sheet",
                "material_name": "A23F",
                "series": "A",
                "application_summary": "",
                "source_paths": [source_doc["file_path"]],
                "review_status": "unreviewed",
            }
            store.save_source_documents([source_doc])
            store.save_material_profiles([profile])

            payload = build_material_profiles_payload(store, {"family": ["纯胶 / Bonding Sheet"]})

            self.assertEqual(payload["profiles"][0]["material_name"], "A23F")

    def test_material_profile_route_returns_parameters(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_source_documents([SOURCE_DOC])
            store.save_material_profiles([a23f_profile()])
            profile = store.material_profiles(query="A23F")[0]
            profile_id = profile["profile_id"]

            store.save_material_parameters(
                [
                    {
                        "profile_id": profile_id,
                        "parameter_key": "tg",
                        "label_zh": "Tg",
                        "value": "待补充",
                        "unit": "",
                        "condition": "",
                        "source_path": SOURCE_DOC["file_path"],
                        "source_locator": "",
                        "confidence": "seed",
                        "review_status": "unreviewed",
                    }
                ]
            )

            seed_missing_parameters_for_store(store, [profile])
            payload = build_material_profile_payload(store, {"id": [str(profile_id)]})

            parameter_keys = {
                parameter["parameter_key"] for parameter in payload["profile"]["parameters"]
            }
            self.assertIn("tg", parameter_keys)
            self.assertIn("cte", parameter_keys)


if __name__ == "__main__":
    unittest.main()
