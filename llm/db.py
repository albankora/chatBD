"""Shared DB connection for the LLM project.
Reuses the same DB_TYPE / env vars as the API project.
"""
import os

DB_TYPE = os.environ.get("DB_TYPE", "postgres")

def get_connection():
    if DB_TYPE == "postgres":
        import psycopg2
        return psycopg2.connect(os.environ["DATABASE_URL"])
    else:
        import pymysql
        return pymysql.connect(
            host=os.environ["DB_HOST"],
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASS"],
            database=os.environ["DB_NAME"],
            cursorclass=pymysql.cursors.DictCursor,
        )

def placeholder():
    """Returns the right param placeholder for the active DB."""
    return "%s"
