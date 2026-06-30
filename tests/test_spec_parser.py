import unittest

from material_learning.spec_parser import derive_category, parse_spec


class SpecParserTest(unittest.TestCase):
    def test_parse_spec_extracts_pi_ad_and_width(self):
        facts = parse_spec("宇部补强，PI=2mil,AD=25um,W250mm")

        self.assertEqual(facts["pi_thickness"], "2mil")
        self.assertEqual(facts["ad_thickness"], "25um")
        self.assertEqual(facts["width"], "250mm")
        self.assertEqual(facts["supplier"], "宇部")

    def test_parse_spec_handles_full_width_punctuation(self):
        facts = parse_spec("SKC补强，PI=8mil，AD=25um，W514mm")

        self.assertEqual(facts["pi_thickness"], "8mil")
        self.assertEqual(facts["ad_thickness"], "25um")
        self.assertEqual(facts["width"], "514mm")

    def test_derive_category_uses_chinese_keywords(self):
        self.assertEqual(derive_category("KTS-PI2025UIH1-2", "宇部补强，PI=2mil"), "补强片")
        self.assertEqual(derive_category("AE15P-25KA", "纯胶膜，AD=25,W250"), "纯胶膜")
        self.assertEqual(derive_category("IF-FD131218NFJ1", "双面压延铜"), "基材 / FCCL")


if __name__ == "__main__":
    unittest.main()
