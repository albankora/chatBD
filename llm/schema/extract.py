"""Extracts DB schema (columns + foreign key relations) and persists it
to the tenant_schemas table.

Usage:
    python schema/extract.py [--tenant default]

Each run inserts a new versioned row. The most recent row per tenant
is the active schema — query tenant_schemas to see history.

Stored JSON shape:
{
  "tables": {
    "orders": [{"column": "id", "type": "integer"}, ...]
  },
  "relations": [
    {
      "from_table": "orders",
      "from_column": "user_id",
      "to_table": "users",
      "to_column": "id",
      "constraint": "orders_user_id_fkey"   // optional
    }
  ]
}
"""
import os, sys, json, argparse
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from db import get_connection, DB_TYPE

def _fetch_columns(conn):
    cur = conn.cursor()
    if DB_TYPE == "postgres":
        cur.execute("""
            SELECT table_name, column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = 'public'
            ORDER BY table_name, ordinal_position
        """)
    else:
        cur.execute("""
            SELECT TABLE_NAME, COLUMN_NAME, DATA_TYPE
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
            ORDER BY TABLE_NAME, ORDINAL_POSITION
        """)

    tables = {}
    for row in cur.fetchall():
        table  = row[0] if not isinstance(row, dict) else row.get("table_name") or row.get("TABLE_NAME")
        column = row[1] if not isinstance(row, dict) else row.get("column_name") or row.get("COLUMN_NAME")
        dtype  = row[2] if not isinstance(row, dict) else row.get("data_type")  or row.get("DATA_TYPE")
        tables.setdefault(table, []).append({"column": column, "type": dtype})

    cur.close()
    return tables

def _fetch_relations(conn):
    """Extract foreign key relationships from information_schema."""
    cur = conn.cursor()
    if DB_TYPE == "postgres":
        cur.execute("""
            SELECT
                tc.constraint_name,
                kcu.table_name        AS from_table,
                kcu.column_name       AS from_column,
                ccu.table_name        AS to_table,
                ccu.column_name       AS to_column
            FROM information_schema.table_constraints AS tc
            JOIN information_schema.key_column_usage AS kcu
                ON tc.constraint_name = kcu.constraint_name
                AND tc.table_schema   = kcu.table_schema
            JOIN information_schema.constraint_column_usage AS ccu
                ON ccu.constraint_name = tc.constraint_name
                AND ccu.table_schema   = tc.table_schema
            WHERE tc.constraint_type = 'FOREIGN KEY'
              AND tc.table_schema    = 'public'
            ORDER BY from_table, from_column
        """)
    else:
        cur.execute("""
            SELECT
                kcu.CONSTRAINT_NAME,
                kcu.TABLE_NAME        AS from_table,
                kcu.COLUMN_NAME       AS from_column,
                kcu.REFERENCED_TABLE_NAME  AS to_table,
                kcu.REFERENCED_COLUMN_NAME AS to_column
            FROM information_schema.KEY_COLUMN_USAGE AS kcu
            JOIN information_schema.TABLE_CONSTRAINTS AS tc
                ON kcu.CONSTRAINT_NAME = tc.CONSTRAINT_NAME
                AND kcu.TABLE_SCHEMA   = tc.TABLE_SCHEMA
            WHERE tc.CONSTRAINT_TYPE = 'FOREIGN KEY'
              AND kcu.TABLE_SCHEMA   = DATABASE()
            ORDER BY from_table, from_column
        """)

    relations = []
    for row in cur.fetchall():
        if isinstance(row, dict):
            relations.append({
                "constraint":   row.get("CONSTRAINT_NAME") or row.get("constraint_name"),
                "from_table":   row.get("from_table"),
                "from_column":  row.get("from_column"),
                "to_table":     row.get("to_table"),
                "to_column":    row.get("to_column"),
            })
        else:
            relations.append({
                "constraint":  row[0],
                "from_table":  row[1],
                "from_column": row[2],
                "to_table":    row[3],
                "to_column":   row[4],
            })

    cur.close()
    return relations

def _fetch_schema(conn):
    return {
        "tables":    _fetch_columns(conn),
        "relations": _fetch_relations(conn),
    }

def _save_to_db(conn, schema: dict, tenant_id: str):
    """Insert a new versioned schema snapshot for this tenant."""
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO tenant_schemas (tenant_id, schema_json) VALUES (%s, %s)",
        (tenant_id, json.dumps(schema)),
    )
    conn.commit()
    cur.close()

def load_latest(tenant_id: str = "default") -> dict:
    """
    Load the most recent schema for a tenant from the DB.
    Returns { "tables": {...}, "relations": [...] }
    """
    conn = get_connection()
    cur  = conn.cursor()
    cur.execute(
        """
        SELECT schema_json FROM tenant_schemas
        WHERE tenant_id = %s
        ORDER BY extracted_at DESC
        LIMIT 1
        """,
        (tenant_id,),
    )
    row = cur.fetchone()
    cur.close()
    conn.close()
    if not row:
        raise ValueError(
            f"No schema found for tenant '{tenant_id}'. "
            "Run: python schema/extract.py --tenant <id>"
        )
    raw = row[0] if not isinstance(row, dict) else row["schema_json"]
    return json.loads(raw)

def extract(tenant_id: str = "default") -> dict:
    conn   = get_connection()
    schema = _fetch_schema(conn)
    _save_to_db(conn, schema, tenant_id)
    conn.close()
    return schema

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tenant", default="default")
    args = parser.parse_args()

    schema = extract(tenant_id=args.tenant)
    tables    = len(schema["tables"])
    relations = len(schema["relations"])
    print(f"Extracted {tables} tables, {relations} relations → tenant_schemas (tenant='{args.tenant}')")
