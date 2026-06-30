from __future__ import annotations

import argparse
import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .document_indexer import scan_documents
from .inventory_importer import import_inventory, import_product_code_workbook
from .learning_content import card_for_category, load_learning_cards
from .store import MaterialStore


ROOT = Path(__file__).resolve().parent.parent
WEB_ROOT = ROOT / "web"
DATA_ROOT = ROOT / "data"
DB_PATH = DATA_ROOT / "material_learning.sqlite"
CARDS_PATH = DATA_ROOT / "learning_cards.json"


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


class MaterialLearningHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, store: MaterialStore, cards: list[dict], **kwargs):
        self.store = store
        self.cards = cards
        super().__init__(*args, directory=str(WEB_ROOT), **kwargs)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/search":
            query = parse_qs(parsed.query).get("q", [""])[0]
            return self._json(build_search_payload(self.store, self.cards, query))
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

    cards = _load_cards()

    def factory(*handler_args, **handler_kwargs):
        return MaterialLearningHandler(*handler_args, store=store, cards=cards, **handler_kwargs)

    server = ThreadingHTTPServer((args.host, args.port), factory)
    print(f"Serving material learning assistant at http://{args.host}:{args.port}/")
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
