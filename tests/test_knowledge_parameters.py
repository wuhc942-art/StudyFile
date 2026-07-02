import unittest

from material_learning.knowledge import extract_parameters_from_text, missing_parameter_rows


class KnowledgeParameterExtractionTest(unittest.TestCase):
    def test_extracts_pi_stiffener_mechanical_values_from_text(self):
        text = "OKT-PI7025 elastic modulus 3.5 GPa tensile strength 180 MPa elongation 45 %"

        rows = extract_parameters_from_text(
            profile_id=7,
            source_path=r"D:\AriFile\奥科泰，科泰顺\OKT-PI7025.xlsx",
            material_family="PI补强 / Stiffener",
            text=text,
            source_locator="Sheet1",
        )

        by_key = {row["parameter_key"]: row for row in rows}
        self.assertEqual(by_key["elastic_modulus"]["value"], "3.5")
        self.assertEqual(by_key["elastic_modulus"]["unit"], "GPa")
        self.assertEqual(by_key["tensile_strength"]["value"], "180")
        self.assertEqual(by_key["tensile_strength"]["unit"], "MPa")
        self.assertEqual(by_key["elongation"]["value"], "45")
        self.assertEqual(by_key["elongation"]["unit"], "%")

    def test_extracts_arisawa_thermal_and_process_values_from_text(self):
        text = "A23F Tg 180 C CTE 30 ppm/C peel strength 1.2 N/mm resin flow 0.15 mm"

        rows = extract_parameters_from_text(
            profile_id=9,
            source_path=r"D:\AriFile\有沢资料\LOW DK 纯胶膜使用说明书--A23F.pdf",
            material_family="纯胶 / Bonding Sheet",
            text=text,
            source_locator="text",
        )

        by_key = {row["parameter_key"]: row for row in rows}
        self.assertEqual(by_key["tg"]["value"], "180")
        self.assertEqual(by_key["tg"]["unit"], "C")
        self.assertEqual(by_key["cte"]["value"], "30")
        self.assertEqual(by_key["cte"]["unit"], "ppm/C")
        self.assertEqual(by_key["peel_strength"]["value"], "1.2")
        self.assertEqual(by_key["peel_strength"]["unit"], "N/mm")
        self.assertEqual(by_key["overflow"]["value"], "0.15")
        self.assertEqual(by_key["overflow"]["unit"], "mm")

    def test_extracts_common_chinese_thermal_and_overflow_labels(self):
        text = "玻璃化转变温度 180 ℃ CTE 30 ppm/C 溢胶 0.15 mm"

        rows = extract_parameters_from_text(
            profile_id=10,
            source_path=r"D:\AriFile\有沢资料\A23F.pdf",
            material_family="纯胶 / Bonding Sheet",
            text=text,
            source_locator="text",
        )

        by_key = {row["parameter_key"]: row for row in rows}
        self.assertEqual(by_key["tg"]["value"], "180")
        self.assertEqual(by_key["tg"]["unit"], "C")
        self.assertEqual(by_key["overflow"]["value"], "0.15")
        self.assertEqual(by_key["overflow"]["unit"], "mm")

    def test_still_extracts_short_chinese_glass_transition_label(self):
        text = "玻璃化温度 175 ℃"

        rows = extract_parameters_from_text(
            profile_id=11,
            source_path=r"D:\AriFile\有沢资料\A23F.pdf",
            material_family="纯胶 / Bonding Sheet",
            text=text,
            source_locator="text",
        )

        by_key = {row["parameter_key"]: row for row in rows}
        self.assertEqual(by_key["tg"]["value"], "175")
        self.assertEqual(by_key["tg"]["unit"], "C")

    def test_missing_rows_are_visible(self):
        rows = missing_parameter_rows(
            profile_id=3,
            source_path=r"D:\AriFile\有沢资料\A23F.pdf",
            material_family="纯胶 / Bonding Sheet",
            existing_keys={"tg"},
        )

        by_key = {row["parameter_key"]: row for row in rows}
        self.assertEqual(by_key["cte"]["value"], "待补充")
        self.assertEqual(by_key["cte"]["confidence"], "low")


if __name__ == "__main__":
    unittest.main()
