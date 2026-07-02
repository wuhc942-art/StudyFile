import unittest
from pathlib import Path

from material_learning.knowledge import (
    PARAMETER_LABELS,
    build_seed_profile,
    classify_knowledge_file,
    material_name_from_file,
)


class KnowledgeClassifierTest(unittest.TestCase):
    def test_classifies_okt_stiffener_tds(self):
        document = classify_knowledge_file(
            Path(r"D:\AriFile\奥科泰，科泰顺\1补强规格书和SGS及MSDS\OKT-PI7025（X）规格承认书.pdf")
        )

        self.assertEqual(document["supplier"], "OKT/KTS")
        self.assertEqual(document["material_family"], "PI补强 / Stiffener")
        self.assertEqual(document["document_type"], "TDS")
        self.assertEqual(document["status"], "indexed")

    def test_classifies_arisawa_bonding_sheet_intro(self):
        document = classify_knowledge_file(
            Path(r"D:\AriFile\有沢资料\A26R-高频低损耗纯胶\A26R的介绍_191010 .pdf")
        )

        self.assertEqual(document["supplier"], "有沢 / Arisawa")
        self.assertEqual(document["material_family"], "纯胶 / Bonding Sheet")
        self.assertEqual(document["document_type"], "INTRO")

    def test_builds_unreviewed_seed_profile_from_document(self):
        document = classify_knowledge_file(Path(r"D:\AriFile\有沢资料\LOW DK 纯胶膜使用说明书--A23F.pdf"))

        profile = build_seed_profile(document)

        self.assertEqual(profile["supplier"], "有沢 / Arisawa")
        self.assertEqual(profile["material_family"], "纯胶 / Bonding Sheet")
        self.assertIn("A23F", profile["material_name"])
        self.assertEqual(profile["review_status"], "unreviewed")

    def test_marks_unknown_material_family_as_pending_judgment(self):
        document = classify_knowledge_file(Path(r"D:\AriFile\未知资料\random-file.pdf"))

        self.assertEqual(document["supplier"], "未识别")
        self.assertEqual(document["material_family"], "待判断")
        self.assertEqual(document["document_type"], "OTHER")
        self.assertEqual(document["status"], "indexed")

    def test_uses_reviewed_parameter_labels(self):
        self.assertEqual(PARAMETER_LABELS["elongation"], "断裂伸长率")

    def test_extracts_common_material_model_names(self):
        self.assertEqual(material_name_from_file("A26R的介绍_191010 .pdf"), "A26R")
        self.assertEqual(material_name_from_file("AE15P溢胶变化图.pdf"), "AE15P")
        self.assertEqual(material_name_from_file("ABC123规格书.pdf"), "ABC123")
        self.assertEqual(material_name_from_file("SGS RoHS CTI600报告.pdf"), "SGS RoHS CTI600报告")
        self.assertEqual(material_name_from_file("IATF16949证书.pdf"), "IATF16949证书")

    def test_does_not_extract_standards_codes_as_material_names(self):
        self.assertEqual(
            material_name_from_file("PI补强 阻燃报告-垂直燃烧-GBT2048-2021.pdf"),
            "PI补强 阻燃报告-垂直燃烧-GBT2048-2021",
        )
        self.assertEqual(material_name_from_file("IEC62321测试报告.pdf"), "IEC62321测试报告")


if __name__ == "__main__":
    unittest.main()
