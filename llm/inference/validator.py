"""SQL validation pipeline.

Three layers:
1. Block write/DDL statements (regex — fast, always runs)
2. sqlglot parse check (AST — catches syntax errors)
3. Execution dry-run (optional — runs EXPLAIN/LIMIT 0 against the real DB)
   Failed queries are logged to the inference_failures table for retraining.
"""
import re, os, sys
import sqlglot

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

BLOCKED = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|TRUNCATE|ALTER|CREATE|GRANT|REVOKE)\b",
    re.IGNORECASE,
)


def validate_sql(sql: str) -> tuple[bool, str]:
    """
    Layers 1 + 2 only (no DB connection needed).
    Returns (is_valid, error_message).
    """
    if not sql or not sql.strip():
        return False, "Empty SQL"

    if BLOCKED.search(sql):
        return False, "Write/DDL statement detected"

    try:
        parsed = sqlglot.parse(sql)
        if not parsed or parsed[0] is None:
            return False, "SQL could not be parsed"
    except sqlglot.errors.ParseError as e:
        return False, f"Parse error: {e}"

    return True, ""


def validate_and_execute(sql: str, db_query_fn, tenant_id: str = "default") -> tuple[bool, str]:
    """
    Layer 3: attempt a dry-run execution (EXPLAIN or LIMIT 0 SELECT).
    db_query_fn: callable that accepts a SQL string and returns (columns, rows).
    Failures are logged to inference_failures for future retraining.
    """
    valid, err = validate_sql(sql)
    if not valid:
        return False, err

    # Wrap in a LIMIT 0 to avoid fetching real data — just validates the query plan
    dry_run = f"SELECT * FROM ({sql}) AS _dry_run LIMIT 0"
    try:
        db_query_fn(dry_run)
        return True, ""
    except Exception as e:
        _log_failure(sql, str(e), tenant_id)
        return False, f"Execution failed: {e}"


def _log_failure(sql: str, error: str, tenant_id: str):
    """Persist failed SQL to inference_failures for retraining analysis."""
    try:
        from db import get_connection
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute(
            """
            INSERT INTO inference_failures (tenant_id, sql, error)
            VALUES (%s, %s, %s)
            """,
            (tenant_id, sql, error),
        )
        conn.commit()
        cur.close()
        conn.close()
    except Exception:
        pass  # never let logging crash inference
