import unittest

from material_learning.advisor import advice_presets, advise_material


class AdvisorTest(unittest.TestCase):
    def test_line_protection_recommends_coverlay(self):
        advice = advise_material("\u5ba2\u6237\u8981\u4fdd\u62a4\u7ebf\u8def\uff0c\u8981\u6c42\u7edd\u7f18\u9632\u6c27\u5316\uff0c\u5f00\u7a97\u7a33\u5b9a")

        self.assertEqual(advice["primary_family"], "\u8986\u76d6\u819c / Coverlay")
        self.assertIn("\u4fdd\u62a4\u7ebf\u8def", advice["why"])
        self.assertIn("\u8986\u76d6\u819c", advice["search_terms"])

    def test_stiffener_peeling_recommends_pi_stiffener_and_adhesive(self):
        advice = advise_material("\u5ba2\u6237\u8bf4\u8fde\u63a5\u5668\u4f4d\u7f6e\u8865\u5f3a\u8131\u843d\uff0c\u63d2\u62d4\u540e\u7fd8\u8d77\u6765")

        self.assertEqual(advice["primary_family"], "PI\u8865\u5f3a / Stiffener")
        self.assertIn("\u7eaf\u80f6 / Bonding Sheet", advice["secondary_families"])
        self.assertIn("\u538b\u5408\u6e29\u5ea6", " ".join(advice["questions"]))

    def test_stiffener_peeling_alone_prioritizes_stiffener(self):
        advice = advise_material("\u5ba2\u6237\u8bf4\u8865\u5f3a\u8131\u843d")

        self.assertEqual(advice["primary_family"], "PI\u8865\u5f3a / Stiffener")
        self.assertIn("\u7eaf\u80f6 / Bonding Sheet", advice["secondary_families"])

    def test_layer_bonding_recommends_pure_adhesive(self):
        advice = advise_material("\u591a\u5c42\u8f6f\u677f\u5c42\u95f4\u7c98\u7ed3\uff0c\u7eaf\u80f6\u538b\u5408\u540e\u8981\u53ef\u9760")

        self.assertEqual(advice["primary_family"], "\u7eaf\u80f6 / Bonding Sheet")
        self.assertIn("\u5c42\u95f4\u7c98\u7ed3", advice["why"])

    def test_dynamic_bending_recommends_fccl(self):
        advice = advise_material("\u5ba2\u6237\u505a\u52a8\u6001\u5f2f\u6298\uff0c\u62c5\u5fc3\u5f2f\u6298\u65ad\u7ebf\u548c\u5c3a\u5bf8\u7a33\u5b9a")

        self.assertEqual(advice["primary_family"], "FCCL / \u57fa\u6750")
        self.assertIn("\u5f2f\u6298\u6b21\u6570", " ".join(advice["questions"]))

    def test_glue_overflow_returns_process_risk(self):
        advice = advise_material("\u5ba2\u6237\u53cd\u9988\u8986\u76d6\u819c\u538b\u5408\u540e\u6ea2\u80f6\u6d41\u80f6")

        self.assertIn("\u6ea2\u80f6", " ".join(advice["risk_checks"]))
        self.assertIn("\u8986\u76d6\u819c", advice["search_terms"])

    def test_empty_input_returns_helpful_empty_result(self):
        advice = advise_material("")

        self.assertEqual(advice["primary_family"], "\u5f85\u5224\u65ad")
        self.assertIn("\u63cf\u8ff0\u5ba2\u6237\u5e94\u7528", advice["why"])

    def test_ambiguous_problem_does_not_default_to_coverlay(self):
        advice = advise_material("\u5ba2\u6237\u53ea\u8bf4\u8d77\u6ce1\u548c\u5206\u5c42")

        self.assertEqual(advice["primary_family"], "\u5f85\u5224\u65ad")
        self.assertIn("\u8d77\u6ce1", " ".join(advice["risk_checks"]))
        self.assertIn("\u5e94\u7528", " ".join(advice["questions"]))

    def test_visible_presets_are_not_confident_wrong_defaults(self):
        presets = advice_presets()
        expected = {
            "\u52a8\u6001\u5f2f\u6298": "FCCL / \u57fa\u6750",
            "\u9759\u6001\u5f2f\u6298": "\u5f85\u5224\u65ad",
            "\u4fdd\u62a4\u7ebf\u8def": "\u8986\u76d6\u819c / Coverlay",
            "\u8d34\u8865\u5f3a": "PI\u8865\u5f3a / Stiffener",
            "\u5c42\u95f4\u7c98\u7ed3": "\u7eaf\u80f6 / Bonding Sheet",
            "\u8010\u9ad8\u6e29": "\u5f85\u5224\u65ad",
            "\u8d77\u6ce1": "\u5f85\u5224\u65ad",
            "\u5206\u5c42": "\u5f85\u5224\u65ad",
            "\u6ea2\u80f6": "\u8986\u76d6\u819c / Coverlay",
            "\u8865\u5f3a\u8131\u843d": "PI\u8865\u5f3a / Stiffener",
            "\u5f2f\u6298\u65ad\u7ebf": "FCCL / \u57fa\u6750",
            "\u5f00\u7a97\u504f\u4f4d": "\u8986\u76d6\u819c / Coverlay",
        }

        for chip in presets["intents"] + presets["problems"]:
            with self.subTest(chip=chip):
                self.assertEqual(advise_material(chip)["primary_family"], expected[chip])

    def test_advice_presets_returns_common_chips(self):
        presets = advice_presets()

        self.assertIn("\u8865\u5f3a\u8131\u843d", presets["problems"])
        self.assertIn("\u52a8\u6001\u5f2f\u6298", presets["intents"])


if __name__ == "__main__":
    unittest.main()
