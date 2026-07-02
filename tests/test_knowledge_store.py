import tempfile
import unittest
from pathlib import Path

from material_learning.store import MaterialStore


SOURCE_DOC = {
    "file_path": r"D:\AriFile\有沢资料\LOW DK 纯胶膜使用说明书--A23F.pdf",
    "file_name": "LOW DK 纯胶膜使用说明书--A23F.pdf",
    "supplier": "有沢 / Arisawa",
    "material_family": "纯胶 / Bonding Sheet",
    "document_type": "TDS",
    "status": "indexed",
}


SECOND_SOURCE_DOC = {
    "file_path": r"D:\AriFile\有沢资料\A23F 补充参数表.pdf",
    "file_name": "A23F 补充参数表.pdf",
    "supplier": "有沢 / Arisawa",
    "material_family": "纯胶 / Bonding Sheet",
    "document_type": "TDS",
    "status": "indexed",
}


def a23f_profile() -> dict:
    return {
        "supplier": "有沢 / Arisawa",
        "material_family": "纯胶 / Bonding Sheet",
        "material_name": "A23F",
        "series": "A23F",
        "application_summary": "低介电损耗纯胶材料",
        "source_paths": [SOURCE_DOC["file_path"]],
        "review_status": "unreviewed",
    }


class KnowledgeStoreTest(unittest.TestCase):
    def test_save_source_documents_and_profiles(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()

            store.save_source_documents([SOURCE_DOC])

            documents = store.source_documents_for_query("A23F")
            self.assertEqual(len(documents), 1)
            self.assertEqual(documents[0]["supplier"], "有沢 / Arisawa")

            store.save_material_profiles([a23f_profile()])

            profiles = store.material_profiles(query="A23F")
            self.assertEqual(len(profiles), 1)
            self.assertEqual(profiles[0]["material_name"], "A23F")
            self.assertEqual(profiles[0]["parameter_summary"]["known"], 0)

    def test_save_parameters_with_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_source_documents([SOURCE_DOC])
            store.save_material_profiles([a23f_profile()])
            profile_id = store.material_profiles(query="A23F")[0]["profile_id"]

            store.save_material_parameters(
                [
                    {
                        "profile_id": profile_id,
                        "parameter_key": "tg",
                        "label_zh": "玻璃化转变温度",
                        "value": "待补充",
                        "unit": "°C",
                        "condition": "",
                        "source_path": SOURCE_DOC["file_path"],
                        "source_locator": "",
                        "confidence": "seed",
                        "review_status": "unreviewed",
                    }
                ]
            )

            profile = store.material_profile(profile_id)

            self.assertIsNotNone(profile)
            self.assertEqual(len(profile["parameters"]), 1)
            self.assertEqual(profile["parameters"][0]["source_file"], SOURCE_DOC["file_name"])
            self.assertEqual(profile["parameters"][0]["value"], "待补充")

    def test_profile_updates_preserve_existing_source_documents(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = MaterialStore(Path(tmp) / "app.sqlite")
            store.ensure_schema()
            store.save_source_documents([SOURCE_DOC, SECOND_SOURCE_DOC])
            store.save_material_profiles([a23f_profile()])
            profile_id = store.material_profiles(query="A23F")[0]["profile_id"]

            metadata_update = a23f_profile()
            metadata_update["application_summary"] = "更新后的应用摘要"
            metadata_update["review_status"] = "reviewing"
            metadata_update.pop("source_paths")
            store.save_material_profiles([metadata_update])

            profile = store.material_profile(profile_id)
            source_files = {document["file_name"] for document in profile["source_documents"]}
            self.assertEqual(source_files, {SOURCE_DOC["file_name"]})

            add_second_source = a23f_profile()
            add_second_source["source_paths"] = [SECOND_SOURCE_DOC["file_path"]]
            store.save_material_profiles([add_second_source])

            profile = store.material_profile(profile_id)
            source_files = {document["file_name"] for document in profile["source_documents"]}
            self.assertEqual(source_files, {SOURCE_DOC["file_name"], SECOND_SOURCE_DOC["file_name"]})


if __name__ == "__main__":
    unittest.main()
