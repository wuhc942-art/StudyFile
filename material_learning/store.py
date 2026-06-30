from __future__ import annotations

from contextlib import closing
from pathlib import Path
import sqlite3


class MaterialStore:
    def __init__(self, path: Path | str):
        self.path = Path(path)

    def _connect(self) -> sqlite3.Connection:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def ensure_schema(self) -> None:
        with closing(self._connect()) as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS products (
                    internal_code TEXT PRIMARY KEY,
                    product_name TEXT NOT NULL,
                    product_spec TEXT NOT NULL,
                    category TEXT NOT NULL,
                    supplier TEXT NOT NULL,
                    unit TEXT NOT NULL,
                    source_workbook TEXT NOT NULL,
                    source_sheet TEXT NOT NULL,
                    pi_thickness TEXT NOT NULL,
                    ad_thickness TEXT NOT NULL,
                    width TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS product_movements (
                    internal_code TEXT PRIMARY KEY,
                    period TEXT NOT NULL,
                    opening_qty REAL NOT NULL,
                    in_qty REAL NOT NULL,
                    out_qty REAL NOT NULL,
                    closing_qty REAL NOT NULL,
                    safety_stock REAL NOT NULL,
                    warning TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS documents (
                    document_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_path TEXT NOT NULL UNIQUE,
                    file_name TEXT NOT NULL,
                    document_type TEXT NOT NULL,
                    report_date TEXT NOT NULL,
                    status TEXT NOT NULL,
                    customer_ready TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_products_name ON products(product_name);
                CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
                CREATE INDEX IF NOT EXISTS idx_products_supplier ON products(supplier);
                CREATE INDEX IF NOT EXISTS idx_documents_type ON documents(document_type);
                CREATE INDEX IF NOT EXISTS idx_documents_name ON documents(file_name);
                """
            )
            conn.commit()

    def save_products(self, products: list[dict]) -> None:
        with closing(self._connect()) as conn:
            conn.executemany(
                """
                INSERT INTO products (
                    internal_code, product_name, product_spec, category, supplier, unit,
                    source_workbook, source_sheet, pi_thickness, ad_thickness, width
                ) VALUES (
                    :internal_code, :product_name, :product_spec, :category, :supplier, :unit,
                    :source_workbook, :source_sheet, :pi_thickness, :ad_thickness, :width
                )
                ON CONFLICT(internal_code) DO UPDATE SET
                    product_name=excluded.product_name,
                    product_spec=excluded.product_spec,
                    category=excluded.category,
                    supplier=excluded.supplier,
                    unit=excluded.unit,
                    source_workbook=excluded.source_workbook,
                    source_sheet=excluded.source_sheet,
                    pi_thickness=excluded.pi_thickness,
                    ad_thickness=excluded.ad_thickness,
                    width=excluded.width
                """,
                products,
            )
            conn.commit()

    def save_movements(self, movements: list[dict]) -> None:
        with closing(self._connect()) as conn:
            conn.executemany(
                """
                INSERT INTO product_movements (
                    internal_code, period, opening_qty, in_qty, out_qty, closing_qty, safety_stock, warning
                ) VALUES (
                    :internal_code, :period, :opening_qty, :in_qty, :out_qty, :closing_qty, :safety_stock, :warning
                )
                ON CONFLICT(internal_code) DO UPDATE SET
                    period=excluded.period,
                    opening_qty=excluded.opening_qty,
                    in_qty=excluded.in_qty,
                    out_qty=excluded.out_qty,
                    closing_qty=excluded.closing_qty,
                    safety_stock=excluded.safety_stock,
                    warning=excluded.warning
                """,
                movements,
            )
            conn.commit()

    def search(self, query: str, limit: int = 20) -> list[dict]:
        exact = str(query or "").strip()
        like = f"%{exact}%"
        with closing(self._connect()) as conn:
            rows = conn.execute(
                """
                SELECT p.*, m.period, m.opening_qty, m.in_qty, m.out_qty, m.closing_qty, m.safety_stock, m.warning
                FROM products p
                LEFT JOIN product_movements m ON m.internal_code = p.internal_code
                WHERE p.internal_code LIKE ?
                   OR p.product_name LIKE ?
                   OR p.product_spec LIKE ?
                   OR p.category LIKE ?
                   OR p.supplier LIKE ?
                ORDER BY
                  CASE WHEN p.internal_code = ? THEN 0 ELSE 1 END,
                  p.internal_code
                LIMIT ?
                """,
                (like, like, like, like, like, exact, limit),
            ).fetchall()

        result: list[dict] = []
        for row in rows:
            item = dict(row)
            item["movement"] = {
                "period": item.pop("period"),
                "opening_qty": item.pop("opening_qty"),
                "in_qty": item.pop("in_qty"),
                "out_qty": item.pop("out_qty"),
                "closing_qty": item.pop("closing_qty"),
                "safety_stock": item.pop("safety_stock"),
                "warning": item.pop("warning"),
            }
            result.append(item)
        return result

    def save_documents(self, documents: list[dict]) -> None:
        with closing(self._connect()) as conn:
            conn.executemany(
                """
                INSERT INTO documents (
                    file_path, file_name, document_type, report_date, status, customer_ready
                ) VALUES (
                    :file_path, :file_name, :document_type, :report_date, :status, :customer_ready
                )
                ON CONFLICT(file_path) DO UPDATE SET
                    file_name=excluded.file_name,
                    document_type=excluded.document_type,
                    report_date=excluded.report_date,
                    status=excluded.status,
                    customer_ready=excluded.customer_ready
                """,
                documents,
            )
            conn.commit()

    def documents_for_query(self, query: str, limit: int = 20) -> list[dict]:
        text = f"%{str(query or '').strip()}%"
        with closing(self._connect()) as conn:
            rows = conn.execute(
                """
                SELECT document_id, file_path, file_name, document_type, report_date, status, customer_ready
                FROM documents
                WHERE file_name LIKE ? OR document_type LIKE ?
                ORDER BY document_type, file_name
                LIMIT ?
                """,
                (text, text, limit),
            ).fetchall()
        return [dict(row) for row in rows]

    def document_by_id(self, document_id: int) -> dict | None:
        with closing(self._connect()) as conn:
            row = conn.execute(
                """
                SELECT document_id, file_path, file_name, document_type, report_date, status, customer_ready
                FROM documents
                WHERE document_id = ?
                """,
                (int(document_id),),
            ).fetchone()
        return dict(row) if row else None

    def set_document_customer_ready(self, document_id: int, ready: bool) -> None:
        with closing(self._connect()) as conn:
            conn.execute(
                "UPDATE documents SET customer_ready = ? WHERE document_id = ?",
                ("true" if ready else "false", int(document_id)),
            )
            conn.commit()
