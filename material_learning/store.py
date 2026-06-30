from __future__ import annotations

from contextlib import closing
from pathlib import Path
import sqlite3


VALID_LEARNING_STATUSES = {"new", "learning", "reviewing", "mastered"}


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
                    internal_code TEXT NOT NULL,
                    period TEXT NOT NULL,
                    opening_qty REAL NOT NULL,
                    in_qty REAL NOT NULL,
                    out_qty REAL NOT NULL,
                    closing_qty REAL NOT NULL,
                    safety_stock REAL NOT NULL,
                    warning TEXT NOT NULL,
                    PRIMARY KEY (internal_code, period)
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

                CREATE TABLE IF NOT EXISTS learning_status (
                    internal_code TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    review_count INTEGER NOT NULL,
                    last_reviewed_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_products_name ON products(product_name);
                CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
                CREATE INDEX IF NOT EXISTS idx_products_supplier ON products(supplier);
                CREATE INDEX IF NOT EXISTS idx_documents_type ON documents(document_type);
                CREATE INDEX IF NOT EXISTS idx_documents_name ON documents(file_name);
                CREATE INDEX IF NOT EXISTS idx_learning_status_status ON learning_status(status);
                """
            )
            self._migrate_movements_table(conn)
            conn.commit()

    def _migrate_movements_table(self, conn: sqlite3.Connection) -> None:
        columns = conn.execute("PRAGMA table_info(product_movements)").fetchall()
        primary_key = [column["name"] for column in sorted(columns, key=lambda item: item["pk"]) if column["pk"]]
        if primary_key == ["internal_code", "period"]:
            return
        conn.executescript(
            """
            ALTER TABLE product_movements RENAME TO product_movements_legacy;
            CREATE TABLE product_movements (
                internal_code TEXT NOT NULL,
                period TEXT NOT NULL,
                opening_qty REAL NOT NULL,
                in_qty REAL NOT NULL,
                out_qty REAL NOT NULL,
                closing_qty REAL NOT NULL,
                safety_stock REAL NOT NULL,
                warning TEXT NOT NULL,
                PRIMARY KEY (internal_code, period)
            );
            INSERT OR REPLACE INTO product_movements (
                internal_code, period, opening_qty, in_qty, out_qty, closing_qty, safety_stock, warning
            )
            SELECT internal_code, period, opening_qty, in_qty, out_qty, closing_qty, safety_stock, warning
            FROM product_movements_legacy;
            DROP TABLE product_movements_legacy;
            """
        )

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
                ON CONFLICT(internal_code, period) DO UPDATE SET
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
                LEFT JOIN product_movements m
                  ON m.internal_code = p.internal_code
                 AND m.period = (
                    SELECT MAX(latest.period)
                    FROM product_movements latest
                    WHERE latest.internal_code = p.internal_code
                 )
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

    def movements_for_code(self, internal_code: str) -> list[dict]:
        with closing(self._connect()) as conn:
            rows = conn.execute(
                """
                SELECT internal_code, period, opening_qty, in_qty, out_qty, closing_qty, safety_stock, warning
                FROM product_movements
                WHERE internal_code = ?
                ORDER BY period
                """,
                (str(internal_code or "").strip(),),
            ).fetchall()
        return [dict(row) for row in rows]

    def learning_status_for_code(self, internal_code: str) -> dict:
        code = str(internal_code or "").strip()
        with closing(self._connect()) as conn:
            row = conn.execute(
                """
                SELECT internal_code, status, review_count, last_reviewed_at, updated_at
                FROM learning_status
                WHERE internal_code = ?
                """,
                (code,),
            ).fetchone()
        if row:
            return dict(row)
        return {
            "internal_code": code,
            "status": "new",
            "review_count": 0,
            "last_reviewed_at": "",
            "updated_at": "",
        }

    def set_learning_status(self, internal_code: str, status: str) -> dict:
        code = str(internal_code or "").strip()
        value = str(status or "").strip()
        if value not in VALID_LEARNING_STATUSES:
            raise ValueError(f"Invalid learning status: {value}")
        with closing(self._connect()) as conn:
            conn.execute(
                """
                INSERT INTO learning_status (
                    internal_code, status, review_count, last_reviewed_at, updated_at
                ) VALUES (
                    ?, ?, 1, datetime('now'), datetime('now')
                )
                ON CONFLICT(internal_code) DO UPDATE SET
                    status=excluded.status,
                    review_count=learning_status.review_count + 1,
                    last_reviewed_at=excluded.last_reviewed_at,
                    updated_at=excluded.updated_at
                """,
                (code, value),
            )
            conn.commit()
        return self.learning_status_for_code(code)

    def _document_state_for_product(self, conn: sqlite3.Connection, product: dict) -> str:
        terms = [
            product.get("internal_code", ""),
            product.get("product_name", ""),
            product.get("supplier", ""),
            product.get("category", ""),
        ]
        docs_by_id = {}
        for term in terms:
            text = f"%{str(term or '').strip()}%"
            for row in conn.execute(
                """
                SELECT document_id, status, customer_ready
                FROM documents
                WHERE file_name LIKE ? OR document_type LIKE ?
                """,
                (text, text),
            ).fetchall():
                docs_by_id[row["document_id"]] = dict(row)
        docs = list(docs_by_id.values())
        if not docs:
            return "missing"
        if any(doc["customer_ready"] == "true" for doc in docs):
            return "customer_ready"
        if any(doc["status"] == "ready" for doc in docs):
            return "ready"
        return "needs_extraction"

    def product_rows(self, query: str = "", category: str = "", status: str = "", limit: int = 80) -> list[dict]:
        safe_limit = max(1, min(int(limit or 80), 200))
        filters = []
        params: list[str | int] = []
        text = str(query or "").strip()
        if text:
            like = f"%{text}%"
            filters.append(
                "(p.internal_code LIKE ? OR p.product_name LIKE ? OR p.product_spec LIKE ? "
                "OR p.category LIKE ? OR p.supplier LIKE ?)"
            )
            params.extend([like, like, like, like, like])
        if category:
            filters.append("p.category = ?")
            params.append(category)
        if status:
            if status not in VALID_LEARNING_STATUSES:
                raise ValueError(f"Invalid learning status: {status}")
            filters.append("COALESCE(ls.status, 'new') = ?")
            params.append(status)
        where = "WHERE " + " AND ".join(filters) if filters else ""
        params.append(safe_limit)
        with closing(self._connect()) as conn:
            rows = conn.execute(
                f"""
                SELECT p.*, m.period, m.opening_qty, m.in_qty, m.out_qty, m.closing_qty, m.safety_stock, m.warning,
                       COALESCE(ls.status, 'new') AS learning_state,
                       COALESCE(ls.review_count, 0) AS review_count,
                       COALESCE(ls.last_reviewed_at, '') AS last_reviewed_at,
                       COALESCE(ls.updated_at, '') AS learning_updated_at
                FROM products p
                LEFT JOIN product_movements m
                  ON m.internal_code = p.internal_code
                 AND m.period = (
                    SELECT MAX(latest.period)
                    FROM product_movements latest
                    WHERE latest.internal_code = p.internal_code
                 )
                LEFT JOIN learning_status ls ON ls.internal_code = p.internal_code
                {where}
                ORDER BY
                  CASE COALESCE(ls.status, 'new')
                    WHEN 'new' THEN 0
                    WHEN 'learning' THEN 1
                    WHEN 'reviewing' THEN 2
                    WHEN 'mastered' THEN 3
                    ELSE 4
                  END,
                  p.internal_code
                LIMIT ?
                """,
                params,
            ).fetchall()
            result = []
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
                item["learning_status"] = {
                    "internal_code": item["internal_code"],
                    "status": item.pop("learning_state"),
                    "review_count": item.pop("review_count"),
                    "last_reviewed_at": item.pop("last_reviewed_at"),
                    "updated_at": item.pop("learning_updated_at"),
                }
                item["document_state"] = self._document_state_for_product(conn, item)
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
                    status=excluded.status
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
