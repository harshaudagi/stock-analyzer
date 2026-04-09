import sqlite3
import pandas as pd
import os
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), "stock_cache.db")


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS stock_cache (
            ticker TEXT,
            period TEXT,
            data TEXT,
            cached_at TEXT,
            PRIMARY KEY (ticker, period)
        )
    """)
    conn.commit()
    conn.close()


def save_to_cache(ticker: str, period: str, df: pd.DataFrame):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    data_json = df.to_json(date_format="iso")
    conn.execute(
        "INSERT OR REPLACE INTO stock_cache VALUES (?, ?, ?, ?)",
        (ticker, period, data_json, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def load_from_cache(ticker: str, period: str, max_age_hours: int = 4) -> pd.DataFrame:
    init_db()
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT data, cached_at FROM stock_cache WHERE ticker=? AND period=?",
        (ticker, period),
    ).fetchone()
    conn.close()

    if row:
        data_json, cached_at = row
        if datetime.now() - datetime.fromisoformat(cached_at) < timedelta(hours=max_age_hours):
            df = pd.read_json(data_json)
            df.index = pd.to_datetime(df.index)
            return df
    return pd.DataFrame()
