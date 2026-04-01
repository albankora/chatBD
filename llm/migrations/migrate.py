"""Runs all pending SQL migrations in order."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from db import get_connection, DB_TYPE

MIGRATIONS_DIR = os.path.dirname(__file__)

def run():
    conn = get_connection()
    cur  = conn.cursor()

    # Track applied migrations
    if DB_TYPE == "postgres":
        cur.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                filename VARCHAR(255) PRIMARY KEY,
                applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
    else:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                filename VARCHAR(255) PRIMARY KEY,
                applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
    conn.commit()

    files = sorted(f for f in os.listdir(MIGRATIONS_DIR) if f.endswith(".sql"))
    for fname in files:
        cur.execute("SELECT 1 FROM schema_migrations WHERE filename = %s", (fname,))
        if cur.fetchone():
            print(f"  skip  {fname}")
            continue
        path = os.path.join(MIGRATIONS_DIR, fname)
        sql  = open(path).read()
        # Strip MySQL-only comment blocks before running on Postgres
        if DB_TYPE == "postgres":
            import re
            sql = re.sub(r"--.*", "", sql)          # strip line comments
            sql = re.sub(r"/\*.*?\*/", "", sql, flags=re.DOTALL)
        for statement in sql.split(";"):
            stmt = statement.strip()
            if stmt:
                cur.execute(stmt)
        cur.execute("INSERT INTO schema_migrations (filename) VALUES (%s)", (fname,))
        conn.commit()
        print(f"  apply {fname}")

    cur.close()
    conn.close()
    print("Migrations complete.")

if __name__ == "__main__":
    run()
