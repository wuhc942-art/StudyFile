from __future__ import annotations

import argparse
import json
import os
import re
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .advisor import advice_presets, advise_material
from .document_indexer import scan_documents
from .inventory_importer import import_inventory, import_product_code_workbook
from .knowledge import import_knowledge_documents, seed_missing_parameters_for_profile
from .learning_content import card_for_category, load_learning_cards
from .store import MaterialStore


ROOT = Path(__file__).resolve().parent.parent
WEB_ROOT = ROOT / "web"
DATA_ROOT = ROOT / "data"
DB_PATH = DATA_ROOT / "material_learning.sqlite"
CARDS_PATH = DATA_ROOT / "learning_cards.json"


def build_advice_payload(query: str, store: MaterialStore | None = None) -> dict:
    advice = advise_material(query)
    if store and advice["primary_family"] != "\u5f85\u5224\u65ad":
        advice["evidence_profiles"] = _evidence_profiles_for_advice(store, advice)
        advice["missing_parameters"] = _missing_parameters_for_advice(advice)
    else:
        advice["evidence_profiles"] = []
        advice["missing_parameters"] = []
    return {"advice": advice}


def _evidence_profiles_for_advice(store: MaterialStore, advice: dict) -> list[dict]:
    advice_values = [
        advice.get("query", ""),
        *advice.get("search_terms", []),
        *advice.get("learning_topics", []),
        *advice.get("risk_checks", []),
    ]
    advice_terms = _evidence_terms(advice_values)
    if not advice_terms:
        return _family_fallback_profiles(store, advice)

    evidence = []
    candidates = _candidate_profiles_for_advice(store, advice, advice_values, advice_terms)
    for profile in candidates:
        detail = store.material_profile(int(profile["profile_id"])) or {}
        source_documents = detail.get("source_documents", [])
        profile_terms = _evidence_terms(
            [
                profile.get("material_name", ""),
                profile.get("series", ""),
                profile.get("application_summary", ""),
                *(
                    f"{document.get('file_name', '')} {document.get('file_path', '')}"
                    for document in source_documents
                ),
            ]
        )
        if advice_terms.intersection(profile_terms):
            evidence.append(profile)
        if len(evidence) >= 5:
            break
    if evidence:
        return evidence
    return _family_fallback_profiles(store, advice)


def _family_fallback_profiles(store: MaterialStore, advice: dict) -> list[dict]:
    fallback = []
    for profile in store.material_profiles(family=advice["primary_family"], limit=3):
        item = dict(profile)
        item["evidence_match"] = "family_fallback"
        item["evidence_note"] = "\u540c\u65cf\u8d44\u6599\uff0c\u9700\u7ed3\u5408\u5ba2\u6237\u53c2\u6570\u786e\u8ba4"
        fallback.append(item)
    return fallback


def _candidate_profiles_for_advice(
    store: MaterialStore,
    advice: dict,
    advice_values: list[str],
    advice_terms: set[str],
) -> list[dict]:
    candidates_by_id = {}
    family = advice["primary_family"]
    for term in _candidate_profile_query_terms(advice_values, advice_terms):
        for profile in store.material_profiles(query=term, family=family, limit=50):
            candidates_by_id.setdefault(profile["profile_id"], profile)
    for profile in store.material_profiles(family=family, limit=20):
        candidates_by_id.setdefault(profile["profile_id"], profile)
    return list(candidates_by_id.values())


def _candidate_profile_query_terms(advice_values: list[str], advice_terms: set[str]) -> list[str]:
    terms = []
    for value in advice_values:
        text = str(value or "").strip()
        if text:
            terms.append(text)
            terms.append(re.sub(r"^\s*\u5ba2\u6237(?:\u8bf4|\u53cd\u9988|\u63d0\u5230)?", "", text).strip())
    terms.extend(sorted(advice_terms, key=len, reverse=True))

    result = []
    seen = set()
    for term in terms:
        normalized = str(term or "").strip()
        if len(normalized) < 2:
            continue
        key = normalized.lower()
        if key in seen:
            continue
        seen.add(key)
        result.append(normalized)
    return result


def _evidence_terms(values: list[str]) -> set[str]:
    domain_terms = {
        "\u8fde\u63a5\u5668",
        "\u8865\u5f3a\u8131\u843d",
        "\u91d1\u624b\u6307",
        "\u63d2\u62d4",
        "\u710a\u76d8",
        "\u5265\u79bb\u5f3a\u5ea6",
        "\u80f6\u539a",
        "\u538b\u5408\u6761\u4ef6",
        "\u5f39\u6027\u6a21\u91cf",
        "\u5c42\u95f4\u7c98\u7ed3",
        "\u7c98\u7ed3",
        "\u8131\u843d",
        "\u8d77\u6ce1",
        "\u5206\u5c42",
        "\u6ea2\u80f6",
        "\u6ea2\u80f6\u91cf",
        "\u6d41\u80f6",
        "\u5f00\u7a97",
        "\u5f00\u7a97\u6761\u4ef6",
        "\u52a8\u6001\u5f2f\u6298",
        "\u9759\u6001\u5f2f\u6298",
        "\u5f2f\u6298\u65ad\u7ebf",
        "\u94dc\u7b94",
        "\u94dc\u7b94\u7c7b\u578b",
        "\u57fa\u6750",
        "\u8986\u76d6\u819c",
        "\u7eaf\u80f6",
        "bonding",
        "coverlay",
        "stiffener",
        "fccl",
        "cte",
        "tg",
    }
    text = " ".join(str(value or "").lower() for value in values)
    terms = {term.lower() for term in domain_terms if term.lower() in text}
    terms.update(re.findall(r"[a-z]+(?:-[a-z0-9]+)*\d*", text))
    return {term for term in terms if len(term) >= 2}


def _missing_parameters_for_advice(advice: dict) -> list[str]:
    family = advice.get("primary_family", "")
    if family == "PI\u8865\u5f3a / Stiffener":
        return ["\u5265\u79bb\u5f3a\u5ea6", "\u80f6\u539a", "\u538b\u5408\u6761\u4ef6", "\u5f39\u6027\u6a21\u91cf"]
    if family == "\u7eaf\u80f6 / Bonding Sheet":
        return ["Tg", "CTE", "\u5265\u79bb\u5f3a\u5ea6", "\u6ea2\u80f6\u91cf", "\u538b\u5408\u6761\u4ef6"]
    if family == "\u8986\u76d6\u819c / Coverlay":
        return ["\u6ea2\u80f6\u91cf", "\u5265\u79bb\u5f3a\u5ea6", "\u5f00\u7a97\u6761\u4ef6", "\u538b\u5408\u6761\u4ef6"]
    if family == "FCCL / \u57fa\u6750":
        return ["CTE", "\u5265\u79bb\u5f3a\u5ea6", "\u94dc\u7b94\u7c7b\u578b", "\u52a8\u6001\u5f2f\u6298\u6761\u4ef6"]
    return []


def build_advice_presets_payload() -> dict:
    return {"presets": advice_presets()}


def build_search_payload(store: MaterialStore, cards: list[dict], query: str) -> dict:
    results = []
    for product in store.search(query):
        product["learning"] = card_for_category(cards, product.get("category", "其他"))
        documents_by_id = {}
        terms = [
            product.get("internal_code", ""),
            product.get("product_name", ""),
            product.get("supplier", ""),
            product.get("category", ""),
        ]
        for term in terms:
            if not term:
                continue
            for document in store.documents_for_query(term):
                documents_by_id[document["document_id"]] = document
        product["documents"] = list(documents_by_id.values())[:6]
        results.append(product)
    return {"query": query, "results": results, "documents": store.documents_for_query(query)}


def build_open_document_payload(store: MaterialStore, document_id: int, open_file: bool = True) -> dict:
    document = store.document_by_id(document_id)
    if not document:
        return {"ok": False, "error": "document not found", "document_id": document_id}
    path = Path(document["file_path"])
    if not path.exists():
        return {
            "ok": False,
            "error": f"file not found: {path}",
            "document_id": document_id,
            "file_path": str(path),
        }
    if open_file and os.name == "nt":
        os.startfile(str(path))  # type: ignore[attr-defined]
    return {"ok": True, "document_id": document_id, "file_path": str(path)}


def _first(params: dict, name: str, default: str = "") -> str:
    return params.get(name, [default])[0]


def build_products_payload(store: MaterialStore, params: dict) -> dict:
    products = store.product_rows(
        query=_first(params, "q"),
        category=_first(params, "category"),
        status=_first(params, "status"),
        limit=int(_first(params, "limit", "80") or "80"),
    )
    return {"products": products}


def build_material_profiles_payload(store: MaterialStore, params: dict) -> dict:
    profiles = store.material_profiles(
        query=_first(params, "q"),
        family=_first(params, "family"),
        supplier=_first(params, "supplier"),
        limit=int(_first(params, "limit", "80") or "80"),
    )
    return {"profiles": profiles}


def seed_missing_parameters_for_store(store: MaterialStore, profiles: list[dict]) -> None:
    rows = []
    for profile in profiles:
        detail = store.material_profile(int(profile["profile_id"]))
        if not detail or not detail.get("source_documents"):
            continue
        source_path = detail["source_documents"][0]["file_path"]
        rows.extend(seed_missing_parameters_for_profile(detail, source_path))
    if rows:
        store.save_material_parameters(rows)


def build_material_profile_payload(store: MaterialStore, params: dict) -> dict:
    profile_id = int((params.get("id") or ["0"])[0] or 0)
    profile = store.material_profile(profile_id)
    if not profile:
        raise ValueError("Material profile not found")
    return {"profile": profile}


def build_product_payload(store: MaterialStore, cards: list[dict], code: str) -> dict:
    payload = build_search_payload(store, cards, code)
    exact = next((item for item in payload["results"] if item["internal_code"] == code), None)
    return {"product": exact, "query": code}


def build_learning_summary(store: MaterialStore) -> dict:
    rows = store.product_rows(limit=200)
    counts = {"new": 0, "learning": 0, "reviewing": 0, "mastered": 0}
    categories = {}
    for row in rows:
        state = row["learning_status"]["status"]
        counts[state] = counts.get(state, 0) + 1
        categories[row["category"]] = categories.get(row["category"], 0) + 1
    queue = [row for row in rows if row["learning_status"]["status"] != "mastered"][:8]
    return {"counts": counts, "categories": categories, "queue": queue}


class MaterialLearningHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, store: MaterialStore, cards: list[dict], **kwargs):
        self.store = store
        self.cards = cards
        super().__init__(*args, directory=str(WEB_ROOT), **kwargs)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/advice":
            query = parse_qs(parsed.query).get("q", [""])[0]
            return self._json(build_advice_payload(query, store=self.store))
        if parsed.path == "/api/advice-presets":
            return self._json(build_advice_presets_payload())
        if parsed.path == "/api/search":
            query = parse_qs(parsed.query).get("q", [""])[0]
            return self._json(build_search_payload(self.store, self.cards, query))
        if parsed.path == "/api/products":
            try:
                payload = build_products_payload(self.store, parse_qs(parsed.query))
            except ValueError as error:
                return self._json({"ok": False, "error": str(error)}, status=400)
            return self._json(payload)
        if parsed.path == "/api/material-profiles":
            try:
                payload = build_material_profiles_payload(self.store, parse_qs(parsed.query))
            except ValueError as error:
                return self._json({"ok": False, "error": str(error)}, status=400)
            return self._json(payload)
        if parsed.path == "/api/material-profile":
            try:
                payload = build_material_profile_payload(self.store, parse_qs(parsed.query))
            except ValueError as error:
                return self._json({"ok": False, "error": str(error)}, status=404)
            return self._json(payload)
        if parsed.path == "/api/product":
            code = parse_qs(parsed.query).get("code", [""])[0]
            return self._json(build_product_payload(self.store, self.cards, code))
        if parsed.path == "/api/learning-summary":
            return self._json(build_learning_summary(self.store))
        if parsed.path == "/api/set-learning-status":
            params = parse_qs(parsed.query)
            code = params.get("code", [""])[0]
            status = params.get("status", [""])[0]
            try:
                learning_status = self.store.set_learning_status(code, status)
            except ValueError as error:
                return self._json({"ok": False, "error": str(error)}, status=400)
            return self._json({"ok": True, "learning_status": learning_status})
        if parsed.path == "/api/documents":
            query = parse_qs(parsed.query).get("q", [""])[0]
            return self._json({"documents": self.store.documents_for_query(query)})
        if parsed.path == "/api/mark-document-ready":
            params = parse_qs(parsed.query)
            document_id = int(params.get("id", ["0"])[0])
            ready = params.get("ready", ["false"])[0] == "true"
            self.store.set_document_customer_ready(document_id, ready)
            return self._json(
                {
                    "ok": True,
                    "document_id": document_id,
                    "customer_ready": "true" if ready else "false",
                }
            )
        if parsed.path == "/api/open-document":
            params = parse_qs(parsed.query)
            document_id = int(params.get("id", ["0"])[0])
            return self._json(build_open_document_payload(self.store, document_id))
        return super().do_GET()

    def _json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def _load_cards() -> list[dict]:
    return load_learning_cards(CARDS_PATH) if CARDS_PATH.exists() else []


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=8787, type=int)
    parser.add_argument("--import-inventory", type=Path, default=None)
    parser.add_argument("--import-product-codes", type=Path, default=None)
    parser.add_argument("--import-documents", type=Path, default=None)
    parser.add_argument("--import-knowledge-documents", action="append", type=Path, default=[])
    args = parser.parse_args()

    store = MaterialStore(DB_PATH)
    store.ensure_schema()
    if args.import_inventory:
        imported = import_inventory(args.import_inventory)
        store.save_products(imported.products)
        store.save_movements(imported.movements)
        print(f"Imported {len(imported.products)} products from {args.import_inventory}")
    if args.import_product_codes:
        imported = import_product_code_workbook(args.import_product_codes)
        store.save_products(imported.products)
        print(f"Imported {len(imported.products)} product codes from {args.import_product_codes}")
    if args.import_documents:
        documents = scan_documents(args.import_documents)
        store.save_documents(documents)
        print(f"Imported {len(documents)} documents from {args.import_documents}")
    for knowledge_path in args.import_knowledge_documents:
        imported = import_knowledge_documents(knowledge_path)
        store.save_source_documents(imported["documents"])
        store.save_material_profiles(imported["profiles"])
        saved_profiles = []
        for profile in imported["profiles"]:
            matches = store.material_profiles(
                query=profile.get("material_name", ""),
                family=profile.get("material_family", ""),
                supplier=profile.get("supplier", ""),
                limit=10,
            )
            saved_profiles.extend(
                match for match in matches if match["material_name"] == profile.get("material_name", "")
            )
        seed_missing_parameters_for_store(store, saved_profiles)
        if imported["parameters"]:
            store.save_material_parameters(imported["parameters"])
        print(
            f"Imported {len(imported['documents'])} knowledge documents, "
            f"{len(imported['profiles'])} profiles, {len(imported['parameters'])} parameters "
            f"from {knowledge_path}"
        )

    cards = _load_cards()

    def factory(*handler_args, **handler_kwargs):
        return MaterialLearningHandler(*handler_args, store=store, cards=cards, **handler_kwargs)

    server = ThreadingHTTPServer((args.host, args.port), factory)
    print(f"Serving material learning assistant at http://{args.host}:{args.port}/")
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
