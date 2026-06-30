from __future__ import annotations

import re


SUPPLIER_KEYWORDS = ["有沢", "宇部", "SKC", "科泰顺", "奥科泰", "松下", "联茂", "殷田"]


def _normalize(text: str) -> str:
    return (
        str(text or "")
        .replace("，", ",")
        .replace("：", ":")
        .replace("＝", "=")
        .replace("（", "(")
        .replace("）", ")")
    )


def _match(pattern: str, text: str) -> str:
    found = re.search(pattern, text, flags=re.IGNORECASE)
    if not found:
        return ""
    return found.group(1).replace(" ", "")


def parse_spec(spec: str) -> dict[str, str]:
    text = _normalize(spec)
    supplier = next((name for name in SUPPLIER_KEYWORDS if name in text), "")
    return {
        "pi_thickness": _match(r"\bPI\s*=\s*([0-9.]+\s*(?:mil|um|μm))", text),
        "ad_thickness": _match(r"\bAD\s*=\s*([0-9.]+\s*(?:mil|um|μm)?)", text),
        "width": _match(r"\bW\s*([0-9.]+\s*mm)", text),
        "supplier": supplier,
        "raw_spec": str(spec or "").strip(),
    }


def derive_category(product_name: str, spec: str) -> str:
    text = f"{product_name or ''} {spec or ''}".lower()
    compact = re.sub(r"\s+", "", text)
    if any(token in text for token in ["屏蔽膜", "emi"]):
        return "屏蔽膜"
    if any(token in text for token in ["覆盖膜", "保护膜", "coverlay", "cvl"]):
        return "覆盖膜"
    if "纯胶" in text or "bonding sheet" in text:
        return "纯胶膜"
    if any(token in text for token in ["基材", "fccl", "压延铜", "电解铜", "铜箔", "双面", "单面"]):
        return "基材 / FCCL"
    if "有沢" in text or "arisawa" in text:
        return "有沢材料"
    if "补强" in text or re.search(r"(?:OKT|KTS)-PI\d{4,5}", compact, flags=re.IGNORECASE):
        return "补强片"
    return "其他"
