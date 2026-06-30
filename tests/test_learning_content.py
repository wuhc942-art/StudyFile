import tempfile
import unittest
from pathlib import Path

from material_learning.learning_content import card_for_category, load_learning_cards


class LearningContentTest(unittest.TestCase):
    def test_load_learning_cards(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cards.json"
            path.write_text(
                '[{"category":"补强片","summary":"用于支撑","key_parameters":[],"sales_talk":"确认用途","common_questions":[],"related_categories":[]}]',
                encoding="utf-8",
            )

            cards = load_learning_cards(path)

            self.assertEqual(cards[0]["category"], "补强片")

    def test_card_for_category_returns_fallback(self):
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

        card = card_for_category(cards, "未知")

        self.assertEqual(card["category"], "未知")
        self.assertIn("还没有", card["summary"])


if __name__ == "__main__":
    unittest.main()
