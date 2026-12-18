import sqlite3
import pandas as pd
import psycopg
from config import DATABASE_MODE, SQLITE_PATH, DATABASE_URL

def connect():
    if DATABASE_MODE == "postgres":
        if not DATABASE_URL:
            raise RuntimeError("DATABASE_URL is missing in .env")
        return psycopg.connect(DATABASE_URL, connect_timeout=15)
    SQLITE_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def read_df(sql, params=()):
    conn = connect()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        rows = cur.fetchall()
        columns = [item.name if hasattr(item, "name") else item[0] for item in cur.description]
        cur.close()
        return pd.DataFrame(rows, columns=columns)
    finally:
        conn.close()
