"""Generates synthetic NL→SQL training pairs and stores them in the DB.
Covers all template types including subqueries, HAVING, DISTINCT, LIKE,
BETWEEN, IN, NULL checks, date filters, and FK-aware joins.

Usage:
    python data/generate.py [--tenant default] [--n 1000] [--overwrite]
"""
import random, sys, argparse
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__file__), ".."))

from db import get_connection
from data.templates import TEMPLATES
from schema.extract import load_latest

RELATION_TYPES = {
    "join", "join_filter", "join_count", "join_aggregate",
    "left_join", "subquery_not_in", "subquery_in",
}

SAMPLE_VALUES  = ["'active'", "'pending'", "1", "100", "true", "'2024-01-01'"]
SAMPLE_LIMITS  = [5, 10, 20, 50]


def build_pairs(schema: dict, n: int = 1000) -> list:
    tables      = schema["tables"]
    relations   = schema["relations"]
    table_names = list(tables.keys())

    if not table_names:
        raise ValueError("Schema has no tables — run schema/extract.py first")

    available = [t for t in TEMPLATES if t not in RELATION_TYPES]
    if relations:
        available += list(RELATION_TYPES)

    pairs = []
    for _ in range(n):
        qtype    = random.choice(available)
        template = random.choice(TEMPLATES[qtype])
        try:
            pair = _build_pair(qtype, template, tables, table_names, relations)
        except (KeyError, IndexError, ValueError):
            continue
        if pair:
            pairs.append(pair)

    return pairs


def _build_pair(qtype, template, tables, table_names, relations):  # noqa: C901
    # ── Basic ─────────────────────────────────────────────────────────────────
    if qtype == "select_all":
        t = _t(table_names)
        return _p(template.format(table=t), f"SELECT * FROM {t}")

    if qtype == "select_columns":
        t = _t(table_names); cols = _c(tables, t)
        if len(cols) < 2: return None
        c1, c2 = random.sample(cols, 2)
        return _p(template.format(table=t, col1=c1, col2=c2), f"SELECT {c1}, {c2} FROM {t}")

    # ── Filtering ─────────────────────────────────────────────────────────────
    if qtype == "filter":
        t = _t(table_names); col = random.choice(_c(tables, t)); v = random.choice(SAMPLE_VALUES)
        return _p(template.format(table=t, col=col, value=v), f"SELECT * FROM {t} WHERE {col} = {v}")

    if qtype == "filter_like":
        t = _t(table_names); col = random.choice(_c(tables, t))
        return _p(template.format(table=t, col=col, value="'val%'"), f"SELECT * FROM {t} WHERE {col} LIKE 'val%'")

    if qtype == "filter_between":
        t = _t(table_names); col = random.choice(_c(tables, t))
        v1, v2 = "10", "100"
        return _p(template.format(table=t, col=col, val1=v1, val2=v2),
                  f"SELECT * FROM {t} WHERE {col} BETWEEN {v1} AND {v2}")

    if qtype == "filter_in":
        t = _t(table_names); col = random.choice(_c(tables, t))
        v1, v2 = random.sample(SAMPLE_VALUES, 2)
        return _p(template.format(table=t, col=col, val1=v1, val2=v2),
                  f"SELECT * FROM {t} WHERE {col} IN ({v1}, {v2})")

    if qtype == "filter_null":
        t = _t(table_names); col = random.choice(_c(tables, t))
        return _p(template.format(table=t, col=col), f"SELECT * FROM {t} WHERE {col} IS NULL")

    if qtype == "filter_not_null":
        t = _t(table_names); col = random.choice(_c(tables, t))
        return _p(template.format(table=t, col=col), f"SELECT * FROM {t} WHERE {col} IS NOT NULL")

    if qtype == "filter_date":
        t = _t(table_names); col = random.choice(_c(tables, t))
        return _p(template.format(table=t, col=col),
                  f"SELECT * FROM {t} WHERE {col} >= DATE_TRUNC('month', CURRENT_DATE)")

    # ── Counting & aggregation ────────────────────────────────────────────────
    if qtype == "count":
        t = _t(table_names)
        return _p(template.format(table=t), f"SELECT COUNT(*) FROM {t}")

    if qtype == "count_distinct":
        t = _t(table_names); col = random.choice(_c(tables, t))
        return _p(template.format(table=t, col=col), f"SELECT COUNT(DISTINCT {col}) FROM {t}")

    if qtype == "aggregate":
        t = _t(table_names); col = random.choice(_c(tables, t))
        agg = random.choice(["AVG", "MAX", "MIN", "SUM"])
        return _p(template.format(table=t, col=col), f"SELECT {agg}({col}) FROM {t}")

    # ── Ordering & limiting ───────────────────────────────────────────────────
    if qtype == "order":
        t = _t(table_names); col = random.choice(_c(tables, t))
        direction = random.choice(["ASC", "DESC"])
        return _p(template.format(table=t, col=col), f"SELECT * FROM {t} ORDER BY {col} {direction}")

    if qtype == "limit":
        t = _t(table_names); n = random.choice(SAMPLE_LIMITS)
        return _p(template.format(table=t, n=n), f"SELECT * FROM {t} LIMIT {n}")

    if qtype == "order_limit":
        t = _t(table_names); col = random.choice(_c(tables, t))
        n = random.choice(SAMPLE_LIMITS); direction = random.choice(["ASC", "DESC"])
        return _p(template.format(table=t, col=col, n=n),
                  f"SELECT * FROM {t} ORDER BY {col} {direction} LIMIT {n}")

    # ── Grouping & having ─────────────────────────────────────────────────────
    if qtype == "group_by":
        t = _t(table_names); col = random.choice(_c(tables, t))
        return _p(template.format(table=t, col=col),
                  f"SELECT {col}, COUNT(*) FROM {t} GROUP BY {col}")

    if qtype == "having":
        t = _t(table_names); col = random.choice(_c(tables, t))
        n = random.choice([2, 5, 10])
        return _p(template.format(table=t, col=col, n=n),
                  f"SELECT {col}, COUNT(*) FROM {t} GROUP BY {col} HAVING COUNT(*) > {n}")

    # ── Distinct ──────────────────────────────────────────────────────────────
    if qtype == "distinct":
        t = _t(table_names); col = random.choice(_c(tables, t))
        return _p(template.format(table=t, col=col), f"SELECT DISTINCT {col} FROM {t}")

    # ── Subqueries (require FK relations) ────────────────────────────────────
    if qtype in ("subquery_not_in", "subquery_in"):
        rel = random.choice(relations)
        ft, fc = rel["from_table"], rel["from_column"]
        tt, tc = rel["to_table"],   rel["to_column"]
        op = "NOT IN" if qtype == "subquery_not_in" else "IN"
        return _p(
            template.format(table=ft, to_table=tt),
            f"SELECT * FROM {ft} WHERE {fc} {op} (SELECT {tc} FROM {tt})",
        )

    # ── Joins (require FK relations) ──────────────────────────────────────────
    rel = random.choice(relations)
    ft, fc = rel["from_table"], rel["from_column"]
    tt, tc = rel["to_table"],   rel["to_column"]
    join_clause = f"{ft} JOIN {tt} ON {ft}.{fc} = {tt}.{tc}"

    if qtype == "join":
        return _p(template.format(from_table=ft, to_table=tt), f"SELECT * FROM {join_clause}")

    if qtype == "join_filter":
        col = random.choice(_c(tables, ft)); v = random.choice(SAMPLE_VALUES)
        return _p(template.format(from_table=ft, to_table=tt, col=col, value=v),
                  f"SELECT * FROM {join_clause} WHERE {ft}.{col} = {v}")

    if qtype == "join_count":
        return _p(template.format(from_table=ft, to_table=tt),
                  f"SELECT {ft}.{fc}, COUNT({tt}.{tc}) AS {tt}_count FROM {join_clause} GROUP BY {ft}.{fc}")

    if qtype == "join_aggregate":
        col = random.choice(_c(tables, tt)); agg = random.choice(["SUM", "AVG", "MAX", "MIN"])
        return _p(template.format(from_table=ft, to_table=tt, col=col),
                  f"SELECT {ft}.{fc}, {agg}({tt}.{col}) FROM {join_clause} GROUP BY {ft}.{fc}")

    if qtype == "left_join":
        return _p(template.format(from_table=ft, to_table=tt),
                  f"SELECT * FROM {ft} LEFT JOIN {tt} ON {ft}.{fc} = {tt}.{tc}")

    return None


# ── Helpers ───────────────────────────────────────────────────────────────────
def _t(table_names): return random.choice(table_names)
def _c(tables, table):
    cols = [c["column"] for c in tables.get(table, [])]
    if not cols: raise ValueError(f"No columns for '{table}'")
    return cols
def _p(question, sql): return {"question": question, "sql": sql}


def save_to_db(pairs: list, tenant_id: str = "default", overwrite: bool = False):
    conn = get_connection()
    cur  = conn.cursor()
    if overwrite:
        cur.execute(
            "DELETE FROM training_pairs WHERE tenant_id = %s AND source = 'generated'",
            (tenant_id,)
        )
        print(f"Cleared existing generated pairs for tenant '{tenant_id}'")
    cur.executemany(
        "INSERT INTO training_pairs (tenant_id, question, sql, source) VALUES (%s, %s, %s, 'generated')",
        [(tenant_id, p["question"], p["sql"]) for p in pairs],
    )
    conn.commit()
    cur.close()
    conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tenant",    default="default")
    parser.add_argument("--n",         type=int, default=1000)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    schema = load_latest(args.tenant)
    pairs  = build_pairs(schema, args.n)
    save_to_db(pairs, tenant_id=args.tenant, overwrite=args.overwrite)

    rel_pairs = sum(1 for p in pairs if "JOIN" in p["sql"] or "IN (" in p["sql"])
    print(
        f"Inserted {len(pairs)} pairs for tenant '{args.tenant}' "
        f"({rel_pairs} relation-based from {len(schema['relations'])} FK relations)"
    )
