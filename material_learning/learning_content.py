from __future__ import annotations

import json
from pathlib import Path


def load_learning_cards(path: Path | str) -> list[dict]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("Learning cards file must contain a list")
    return data


def card_for_category(cards: list[dict], category: str) -> dict:
    wanted = str(category or "其他").strip() or "其他"
    for card in cards:
        if card.get("category") == wanted:
            return card
    return {
        "category": wanted,
        "summary": f"{wanted} 还没有学习卡片，需要整理用途、参数和销售问答。",
        "key_parameters": [],
        "sales_talk": "先确认客户用途、规格参数和资料要求。",
        "common_questions": [],
        "related_categories": [],
    }
