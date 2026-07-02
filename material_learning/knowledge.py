from __future__ import annotations

from pathlib import Path
import re


SUPPORTED_KNOWLEDGE_EXTENSIONS = {
    ".pdf",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".ppt",
    ".pptx",
    ".jpg",
    ".jpeg",
    ".png",
    ".tif",
    ".tiff",
    ".zip",
    ".rar",
}

PARAMETER_LABELS = {
    "pi_thickness": "PI厚度",
    "adhesive_thickness": "胶厚",
    "total_thickness": "总厚度",
    "hardness": "硬度",
    "elastic_modulus": "弹性模量",
    "tensile_strength": "拉伸强度",
    "elongation": "断裂伸长率",
    "density": "密度",
    "storage_condition": "储存条件",
    "shelf_life": "保质期",
    "overflow": "溢胶",
    "peel_strength": "剥离强度",
    "tg": "玻璃化转变温度",
    "cte": "热膨胀系数",
    "low_dk": "低介电常数",
    "ion_migration": "离子迁移",
    "press_condition": "压合条件",
}

FAMILY_PARAMETER_KEYS = {
    "PI补强 / Stiffener": [
        "pi_thickness",
        "adhesive_thickness",
        "hardness",
        "elastic_modulus",
        "tensile_strength",
        "elongation",
        "density",
        "storage_condition",
        "shelf_life",
    ],
    "纯胶 / Bonding Sheet": [
        "overflow",
        "peel_strength",
        "tg",
        "cte",
        "low_dk",
        "ion_migration",
        "press_condition",
    ],
    "覆盖膜 / Coverlay": [
        "overflow",
        "peel_strength",
        "tg",
        "cte",
        "press_condition",
    ],
    "FCCL / 基材": [
        "peel_strength",
        "tg",
        "cte",
        "low_dk",
    ],
}

_NUMBER_PATTERN = r"(?P<value>\d+(?:\.\d+)?)"

PARAMETER_PATTERNS = {
    "elastic_modulus": re.compile(
        rf"(?:elastic\s+modulus|弹性模量)\s*[:：]?\s*{_NUMBER_PATTERN}\s*(?P<unit>GPa|MPa|Pa)",
        re.IGNORECASE,
    ),
    "tensile_strength": re.compile(
        rf"(?:tensile\s+strength|拉伸强度)\s*[:：]?\s*{_NUMBER_PATTERN}\s*(?P<unit>MPa|GPa|Pa)",
        re.IGNORECASE,
    ),
    "elongation": re.compile(
        rf"(?:elongation|断裂伸长率)\s*[:：]?\s*{_NUMBER_PATTERN}\s*(?P<unit>%)",
        re.IGNORECASE,
    ),
    "tg": re.compile(
        rf"(?:Tg|玻璃化温度|玻璃化转变温度)\s*[:：]?\s*{_NUMBER_PATTERN}\s*(?P<unit>°?C|℃)",
        re.IGNORECASE,
    ),
    "cte": re.compile(
        rf"(?:CTE|热膨胀系数)\s*[:：]?\s*{_NUMBER_PATTERN}\s*(?P<unit>ppm\s*/\s*°?C|ppm\s*/\s*℃)",
        re.IGNORECASE,
    ),
    "peel_strength": re.compile(
        rf"(?:peel\s+strength|剥离强度)\s*[:：]?\s*{_NUMBER_PATTERN}\s*(?P<unit>N\s*/\s*mm)",
        re.IGNORECASE,
    ),
    "overflow": re.compile(
        rf"(?:resin\s+flow|overflow|溢胶量|溢胶)\s*[:：]?\s*{_NUMBER_PATTERN}\s*(?P<unit>mm)",
        re.IGNORECASE,
    ),
}

SUPPLIER_RULES = [
    ("有沢 / Arisawa", ("有沢", "arisawa")),
    ("OKT/KTS", ("奥科泰", "科泰顺", "okt", "kts")),
    ("宇部 / UBE", ("宇部", "ube")),
    ("SKC", ("skc",)),
]

MATERIAL_FAMILY_RULES = [
    ("PI补强 / Stiffener", ("补强", "硬度", "弹性模量", "stiffener", "pi7025", "pi8025")),
    ("纯胶 / Bonding Sheet", ("纯胶", "胶膜", "bonding", "bondply", "adhesive", "a26r", "a23f")),
    ("覆盖膜 / Coverlay", ("覆盖膜", "感光覆盖膜", "coverlay", "cvl")),
    ("FCCL / 基材", ("基材", "铜箔", "fccl")),
]

DOCUMENT_TYPE_RULES = [
    ("TDS", ("规格", "承认书", "tds", "datasheet")),
    ("MSDS", ("msds", "sds", "安全")),
    ("CERT", ("sgs", "rohs", "卤素", "halogen", "pfos", "tsca", "cti", "iatf", "16949")),
    ("INTRO", ("介绍", "使用说明", "命名规则", "彩页")),
    ("TEST_DATA", ("性能", "弹性模量", "硬度", "溢胶", "剥离", "tg", "cte", "离子迁移")),
]

MODEL_PATTERNS = [
    re.compile(r"OKT[-_\s]?PI\d{4}", re.IGNORECASE),
    re.compile(r"(?<![A-Z0-9])AE\d{2}[A-Z]?(?![A-Z0-9])", re.IGNORECASE),
    re.compile(r"(?<![A-Z0-9])A\d{2}[A-Z](?![A-Z0-9])", re.IGNORECASE),
    re.compile(
        r"(?<![A-Z0-9])(?!(?:CTI|IATF|SGS|ROHS|PFOS|TSCA|MSDS|SDS)\d)[A-Z]{2,}\d{2,}[A-Z]?(?![A-Z0-9])",
        re.IGNORECASE,
    ),
]

STANDARD_CODE_PATTERN = re.compile(r"^(?:GBT|GB\d|GBT\d|IEC\d|ISO\d|ASTM[A-Z]?\d|UL\d)", re.IGNORECASE)


def classify_knowledge_file(path: Path | str) -> dict[str, str]:
    file_path = Path(path)
    searchable = _normalize_search_text(str(file_path))
    suffix = file_path.suffix.lower()

    document_type = "OTHER"
    if suffix in {".zip", ".rar"}:
        document_type = "ARCHIVE"
    else:
        for candidate, keywords in DOCUMENT_TYPE_RULES:
            if _contains_any(searchable, keywords):
                document_type = candidate
                break

    return {
        "file_path": str(file_path),
        "file_name": file_path.name,
        "supplier": _first_match(searchable, SUPPLIER_RULES, "未识别"),
        "material_family": _first_match(searchable, MATERIAL_FAMILY_RULES, "待判断"),
        "document_type": document_type,
        "status": "needs_extraction" if document_type == "ARCHIVE" else "indexed",
    }


def material_name_from_file(file_name: str) -> str:
    stem = Path(file_name).stem.strip()
    for pattern in MODEL_PATTERNS:
        match = pattern.search(stem)
        if match and not _is_standard_code(match.group(0)):
            return _normalize_model_name(match.group(0))
    return stem


def explicit_material_name_from_file(file_name: str) -> str:
    stem = Path(file_name).stem.strip()
    for pattern in MODEL_PATTERNS:
        match = pattern.search(stem)
        if match and not _is_standard_code(match.group(0)):
            return _normalize_model_name(match.group(0))
    return ""


def build_seed_profile(document: dict[str, str]) -> dict[str, object]:
    material_name = material_name_from_file(document.get("file_name", ""))
    return {
        "supplier": document.get("supplier", "未识别"),
        "material_family": document.get("material_family", "未识别"),
        "material_name": material_name,
        "series": _series_from_material_name(material_name),
        "application_summary": "",
        "source_paths": [document["file_path"]] if document.get("file_path") else [],
        "review_status": "unreviewed",
    }


def import_knowledge_documents(root: Path | str) -> dict:
    base = Path(root)
    if not base.exists():
        raise FileNotFoundError(base)
    files = [base] if base.is_file() else sorted(path for path in base.rglob("*") if path.is_file())
    documents = []
    profiles_by_key = {}
    for path in files:
        if path.name.lower() == "thumbs.db":
            continue
        if path.suffix.lower() not in SUPPORTED_KNOWLEDGE_EXTENSIONS:
            continue
        document = classify_knowledge_file(path)
        documents.append(document)
        if document["material_family"] == "待判断":
            continue
        if not explicit_material_name_from_file(document["file_name"]):
            continue
        profile = build_seed_profile(document)
        key = (profile["supplier"], profile["material_family"], profile["material_name"])
        existing = profiles_by_key.get(key)
        if existing:
            existing["source_paths"].extend(profile["source_paths"])
        else:
            profiles_by_key[key] = profile
    return {"documents": documents, "profiles": list(profiles_by_key.values()), "parameters": []}


def extract_parameters_from_text(
    profile_id: int,
    source_path: str,
    material_family: str,
    text: str,
    source_locator: str,
) -> list[dict]:
    allowed_keys = set(FAMILY_PARAMETER_KEYS.get(material_family, []))
    if not allowed_keys:
        return []

    rows = []
    for key, pattern in PARAMETER_PATTERNS.items():
        if key not in allowed_keys:
            continue
        match = pattern.search(text)
        if not match:
            continue
        rows.append(
            _parameter_row(
                profile_id=profile_id,
                source_path=source_path,
                source_locator=source_locator,
                key=key,
                value=match.group("value"),
                unit=_normalize_parameter_unit(key, match.group("unit")),
                confidence="medium",
            )
        )
    return rows


def missing_parameter_rows(
    profile_id: int,
    source_path: str,
    material_family: str,
    existing_keys: set[str],
) -> list[dict]:
    return [
        _parameter_row(
            profile_id=profile_id,
            source_path=source_path,
            source_locator="missing",
            key=key,
            value="待补充",
            unit="",
            confidence="low",
        )
        for key in FAMILY_PARAMETER_KEYS.get(material_family, [])
        if key not in existing_keys
    ]


def seed_missing_parameters_for_profile(profile: dict, source_path: str) -> list[dict]:
    existing_keys = {row["parameter_key"] for row in profile.get("parameters", []) if row.get("parameter_key")}
    return missing_parameter_rows(
        profile_id=profile.get("profile_id"),
        source_path=source_path,
        material_family=profile.get("material_family", ""),
        existing_keys=existing_keys,
    )


def _parameter_row(
    profile_id: int,
    source_path: str,
    source_locator: str,
    key: str,
    value: str,
    unit: str,
    confidence: str,
) -> dict:
    return {
        "profile_id": profile_id,
        "parameter_key": key,
        "label_zh": PARAMETER_LABELS.get(key, key),
        "value": value,
        "unit": unit,
        "condition": "",
        "source_path": source_path,
        "source_locator": source_locator,
        "confidence": confidence,
        "review_status": "unreviewed",
    }


def _normalize_parameter_unit(key: str, unit: str) -> str:
    if key == "tg":
        return "C"
    if key == "cte":
        return "ppm/C"
    compact = re.sub(r"\s+", "", unit)
    unit_map = {
        "gpa": "GPa",
        "mpa": "MPa",
        "pa": "Pa",
        "n/mm": "N/mm",
        "mm": "mm",
        "%": "%",
    }
    return unit_map.get(compact.lower(), compact)


def _normalize_search_text(value: str) -> str:
    return value.replace("\\", "/").lower()


def _contains_any(value: str, keywords: tuple[str, ...]) -> bool:
    return any(keyword.lower() in value for keyword in keywords)


def _first_match(value: str, rules: list[tuple[str, tuple[str, ...]]], default: str) -> str:
    for result, keywords in rules:
        if _contains_any(value, keywords):
            return result
    return default


def _normalize_model_name(value: str) -> str:
    return re.sub(r"[-_\s]+", "-", value).upper()


def _is_standard_code(value: str) -> bool:
    compact = re.sub(r"[^A-Z0-9]", "", value.upper())
    return bool(STANDARD_CODE_PATTERN.match(compact))


def _series_from_material_name(material_name: str) -> str:
    match = re.match(r"([A-Z]+|OKT-PI)", material_name.upper())
    return match.group(1) if match else ""
