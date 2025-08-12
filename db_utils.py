# db_utils.py
import sqlite3

def init_db(conn: sqlite3.Connection):
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY,
            title TEXT,
            path TEXT,
            content_snippet TEXT,
            entities TEXT,
            keywords TEXT
        )
    """)
    conn.commit()