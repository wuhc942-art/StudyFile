from __future__ import annotations

from pathlib import Path
import re


SUPPORTED_EXTENSIONS = {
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
DOCUMENT_TYPES = [
    ("MSDS", ["msds", "安全资料", "安全数据", "sds"]),
    ("SGS", ["sgs"]),
    ("TSCA", ["tsca"]),
    ("PFOS", ["pfos"]),
    ("CTI", ["cti"]),
    ("IATF", ["iatf", "16949"]),
]


def classify_document(file_name: str) -> dict[str, str]:
    name = str(file_name or "")
    lower = name.lower()
    doc_type = "其他"
    for candidate, keywords in DOCUMENT_TYPES:
        if any(keyword in lower or keyword in name for keyword in keywords):
            doc_type = candidate
            break

    report_date = ""
    date_match = re.search(r"(20\d{2})[.\-年_ ]?(\d{1,2})?[.\-月_ ]?(\d{1,2})?", name)
    if date_match:
        year, month, day = date_match.group(1), date_match.group(2), date_match.group(3)
        if month and day:
            report_date = f"{year}-{int(month):02d}-{int(day):02d}"
        elif month:
            report_date = f"{year}-{int(month):02d}"
        else:
            report_date = year

    return {
        "file_name": name,
        "document_type": doc_type,
        "report_date": report_date,
        "status": "ready" if doc_type != "其他" else "needs_confirmation",
        "customer_ready": "false",
    }


def scan_documents(root: Path | str) -> list[dict]:
    base = Path(root)
    if base.is_file() and base.suffix.lower() in {".rar", ".zip"}:
        item = {
            "file_path": str(base),
            "file_name": base.name,
            "document_type": "ARCHIVE",
            "report_date": "",
            "status": "needs_extraction",
            "customer_ready": "false",
        }
        return [item]

    docs: list[dict] = []
    for path in base.rglob("*"):
        if not path.is_file():
            continue
        if path.name.lower() == "thumbs.db":
            continue
        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        item = classify_document(path.name)
        item["file_path"] = str(path)
        docs.append(item)
    return sorted(docs, key=lambda item: item["file_path"])
