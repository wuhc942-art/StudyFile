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

                CREATE TABLE IF NOT EXISTS source_documents (
                    document_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_path TEXT NOT NULL UNIQUE,
                    file_name TEXT NOT NULL,
                    supplier TEXT NOT NULL,
                    material_family TEXT NOT NULL,
                    document_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    indexed_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS material_profiles (
                    profile_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    supplier TEXT NOT NULL,
                    material_family TEXT NOT NULL,
                    material_name TEXT NOT NULL,
                    series TEXT NOT NULL,
                    application_summary TEXT NOT NULL,
                    review_status TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    UNIQUE(supplier, material_family, material_name)
                );

                CREATE TABLE IF NOT EXISTS profile_source_documents (
                    profile_id INTEGER NOT NULL,
                    document_id INTEGER NOT NULL,
                    PRIMARY KEY(profile_id, document_id)
                );

                CREATE TABLE IF NOT EXISTS material_parameters (
                    parameter_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    profile_id INTEGER NOT NULL,
                    parameter_key TEXT NOT NULL,
                    label_zh TEXT NOT NULL,
                    value TEXT NOT NULL,
                    unit TEXT NOT NULL,
                    condition TEXT NOT NULL,
                    source_document_id INTEGER NOT NULL,
                    source_locator TEXT NOT NULL,
                    confidence TEXT NOT NULL,
                    review_status TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    UNIQUE(profile_id, parameter_key, condition, source_document_id)
                );

                CREATE TABLE IF NOT EXISTS customer_problem_links (
                    problem_key TEXT PRIMARY KEY,
                    problem_label TEXT NOT NULL,
                    material_family TEXT NOT NULL,
                    parameter_keys TEXT NOT NULL,
                    questions_to_ask TEXT NOT NULL,
                    risk_notes TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_products_name ON products(product_name);
                CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
                CREATE INDEX IF NOT EXISTS idx_products_supplier ON products(supplier);
                CREATE INDEX IF NOT EXISTS idx_documents_type ON documents(document_type);
                CREATE INDEX IF NOT EXISTS idx_documents_name ON documents(file_name);
                CREATE INDEX IF NOT EXISTS idx_learning_status_status ON learning_status(status);
                CREATE INDEX IF NOT EXISTS idx_source_documents_name ON source_documents(file_name);
                CREATE INDEX IF NOT EXISTS idx_material_profiles_family ON material_profiles(material_family);
                CREATE INDEX IF NOT EXISTS idx_material_parameters_key ON material_parameters(parameter_key);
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

    def save_source_documents(self, documents: list[dict]) -> None:
        rows = [
            {
                "file_path": str(document.get("file_path", "")).strip(),
                "file_name": str(document.get("file_name", "")).strip(),
                "supplier": str(document.get("supplier", "")).strip(),
                "material_family": str(document.get("material_family", "")).strip(),
                "document_type": str(document.get("document_type", "")).strip(),
                "status": str(document.get("status", "")).strip(),
            }
            for document in documents
            if str(document.get("file_path", "")).strip()
        ]
        with closing(self._connect()) as conn:
            conn.executemany(
                """
                INSERT INTO source_documents (
                    file_path, file_name, supplier, material_family, document_type, status, indexed_at
                ) VALUES (
                    :file_path, :file_name, :supplier, :material_family, :document_type, :status, datetime('now')
                )
                ON CONFLICT(file_path) DO UPDATE SET
                    file_name=excluded.file_name,
                    supplier=excluded.supplier,
                    material_family=excluded.material_family,
                    document_type=excluded.document_type,
                    status=excluded.status,
                    indexed_at=excluded.indexed_at
                """,
                rows,
            )
            conn.commit()

    def source_documents_for_query(self, query: str = "", limit: int = 50) -> list[dict]:
        safe_limit = max(1, min(int(limit or 50), 200))
        text = f"%{str(query or '').strip()}%"
        with closing(self._connect()) as conn:
            rows = conn.execute(
                """
                SELECT document_id, file_path, file_name, supplier, material_family, document_type, status, indexed_at
                FROM source_documents
                WHERE file_path LIKE ?
                   OR file_name LIKE ?
                   OR supplier LIKE ?
                   OR material_family LIKE ?
                   OR document_type LIKE ?
                   OR status LIKE ?
                ORDER BY supplier, material_family, file_name
                LIMIT ?
                """,
                (text, text, text, text, text, text, safe_limit),
            ).fetchall()
        return [dict(row) for row in rows]

    def _source_document_id(self, conn: sqlite3.Connection, file_path: str) -> int | None:
        row = conn.execute(
            "SELECT document_id FROM source_documents WHERE file_path = ?",
            (str(file_path or "").strip(),),
        ).fetchone()
        return int(row["document_id"]) if row else None

    def save_material_profiles(self, profiles: list[dict]) -> None:
        with closing(self._connect()) as conn:
            for profile in profiles:
                values = {
                    "supplier": str(profile.get("supplier", "")).strip(),
                    "material_family": str(profile.get("material_family", "")).strip(),
                    "material_name": str(profile.get("material_name", "")).strip(),
                    "series": str(profile.get("series", "")).strip(),
                    "application_summary": str(profile.get("application_summary", "")).strip(),
                    "review_status": str(profile.get("review_status", "")).strip(),
                }
                if not values["supplier"] or not values["material_family"] or not values["material_name"]:
                    continue
                conn.execute(
                    """
                    INSERT INTO material_profiles (
                        supplier, material_family, material_name, series,
                        application_summary, review_status, updated_at
                    ) VALUES (
                        :supplier, :material_family, :material_name, :series,
                        :application_summary, :review_status, datetime('now')
                    )
                    ON CONFLICT(supplier, material_family, material_name) DO UPDATE SET
                        series=excluded.series,
                        application_summary=excluded.application_summary,
                        review_status=excluded.review_status,
                        updated_at=excluded.updated_at
                    """,
                    values,
                )
                row = conn.execute(
                    """
                    SELECT profile_id
                    FROM material_profiles
                    WHERE supplier = ? AND material_family = ? AND material_name = ?
                    """,
                    (values["supplier"], values["material_family"], values["material_name"]),
                ).fetchone()
                if not row:
                    continue
                profile_id = int(row["profile_id"])
                conn.execute("DELETE FROM profile_source_documents WHERE profile_id = ?", (profile_id,))
                for source_path in profile.get("source_paths", []):
                    document_id = self._source_document_id(conn, source_path)
                    if document_id is None:
                        continue
                    conn.execute(
                        """
                        INSERT OR IGNORE INTO profile_source_documents (profile_id, document_id)
                        VALUES (?, ?)
                        """,
                        (profile_id, document_id),
                    )
            conn.commit()

    def material_profiles(
        self, query: str = "", family: str = "", supplier: str = "", limit: int = 80
    ) -> list[dict]:
        safe_limit = max(1, min(int(limit or 80), 200))
        filters = []
        params: list[str | int] = []
        text = str(query or "").strip()
        if text:
            like = f"%{text}%"
            filters.append(
                "(mp.material_name LIKE ? OR mp.series LIKE ? OR mp.application_summary LIKE ? "
                "OR mp.material_family LIKE ? OR mp.supplier LIKE ?)"
            )
            params.extend([like, like, like, like, like])
        if family:
            filters.append("mp.material_family = ?")
            params.append(family)
        if supplier:
            filters.append("mp.supplier = ?")
            params.append(supplier)
        where = "WHERE " + " AND ".join(filters) if filters else ""
        params.append(safe_limit)
        with closing(self._connect()) as conn:
            rows = conn.execute(
                f"""
                SELECT mp.profile_id, mp.supplier, mp.material_family, mp.material_name, mp.series,
                       mp.application_summary, mp.review_status, mp.updated_at,
                       COUNT(mpa.parameter_id) AS parameter_total,
                       SUM(CASE WHEN mpa.value != '待补充' THEN 1 ELSE 0 END) AS parameter_known
                FROM material_profiles mp
                LEFT JOIN material_parameters mpa ON mpa.profile_id = mp.profile_id
                {where}
                GROUP BY mp.profile_id
                ORDER BY mp.supplier, mp.material_family, mp.material_name
                LIMIT ?
                """,
                params,
            ).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            item["parameter_summary"] = {
                "total": item.pop("parameter_total"),
                "known": item.pop("parameter_known") or 0,
            }
            result.append(item)
        return result

    def save_material_parameters(self, parameters: list[dict]) -> None:
        with closing(self._connect()) as conn:
            for parameter in parameters:
                source_document_id = self._source_document_id(conn, parameter.get("source_path", ""))
                if source_document_id is None:
                    continue
                values = {
                    "profile_id": int(parameter.get("profile_id", 0)),
                    "parameter_key": str(parameter.get("parameter_key", "")).strip(),
                    "label_zh": str(parameter.get("label_zh", "")).strip(),
                    "value": str(parameter.get("value", "")).strip(),
                    "unit": str(parameter.get("unit", "")).strip(),
                    "condition": str(parameter.get("condition", "")).strip(),
                    "source_document_id": source_document_id,
                    "source_locator": str(parameter.get("source_locator", "")).strip(),
                    "confidence": str(parameter.get("confidence", "")).strip(),
                    "review_status": str(parameter.get("review_status", "")).strip(),
                }
                if not values["profile_id"] or not values["parameter_key"]:
                    continue
                conn.execute(
                    """
                    INSERT INTO material_parameters (
                        profile_id, parameter_key, label_zh, value, unit, condition,
                        source_document_id, source_locator, confidence, review_status, updated_at
                    ) VALUES (
                        :profile_id, :parameter_key, :label_zh, :value, :unit, :condition,
                        :source_document_id, :source_locator, :confidence, :review_status, datetime('now')
                    )
                    ON CONFLICT(profile_id, parameter_key, condition, source_document_id) DO UPDATE SET
                        label_zh=excluded.label_zh,
                        value=excluded.value,
                        unit=excluded.unit,
                        source_locator=excluded.source_locator,
                        confidence=excluded.confidence,
                        review_status=excluded.review_status,
                        updated_at=excluded.updated_at
                    """,
                    values,
                )
            conn.commit()

    def material_profile(self, profile_id: int) -> dict | None:
        with closing(self._connect()) as conn:
            row = conn.execute(
                """
                SELECT profile_id, supplier, material_family, material_name, series,
                       application_summary, review_status, updated_at
                FROM material_profiles
                WHERE profile_id = ?
                """,
                (int(profile_id),),
            ).fetchone()
            if not row:
                return None
            profile = dict(row)
            parameter_rows = conn.execute(
                """
                SELECT mp.parameter_id, mp.profile_id, mp.parameter_key, mp.label_zh, mp.value,
                       mp.unit, mp.condition, mp.source_document_id, mp.source_locator,
                       mp.confidence, mp.review_status, mp.updated_at,
                       sd.file_name AS source_file, sd.file_path AS source_path
                FROM material_parameters mp
                JOIN source_documents sd ON sd.document_id = mp.source_document_id
                WHERE mp.profile_id = ?
                ORDER BY mp.parameter_key, mp.condition, sd.file_name
                """,
                (int(profile_id),),
            ).fetchall()
            source_rows = conn.execute(
                """
                SELECT sd.document_id, sd.file_path, sd.file_name, sd.supplier, sd.material_family,
                       sd.document_type, sd.status, sd.indexed_at
                FROM source_documents sd
                JOIN profile_source_documents psd ON psd.document_id = sd.document_id
                WHERE psd.profile_id = ?
                ORDER BY sd.supplier, sd.material_family, sd.file_name
                """,
                (int(profile_id),),
            ).fetchall()
        profile["parameters"] = [dict(parameter) for parameter in parameter_rows]
        profile["source_documents"] = [dict(source) for source in source_rows]
        return profile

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
