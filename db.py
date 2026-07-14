"""SQLite storage for the BloodBridge donor registry."""

import sqlite3
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "data" / "bloodbridge.db"
SEED_CSV = BASE_DIR / "data" / "seed_donors.csv"

SCHEMA = """
CREATE TABLE IF NOT EXISTS donors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT NOT NULL,
    blood_group TEXT NOT NULL,
    district TEXT NOT NULL,
    last_donation TEXT,
    registered_on TEXT DEFAULT (date('now'))
);
"""


def get_connection():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute(SCHEMA)
    return conn


def init_db(force=False):
    """Create the database and load the synthetic seed donors on first run."""
    conn = get_connection()
    count = conn.execute("SELECT COUNT(*) FROM donors").fetchone()[0]
    if (force or count == 0) and SEED_CSV.exists():
        seed = pd.read_csv(SEED_CSV)
        seed.to_sql("donors", conn, if_exists="append", index=False)
        conn.commit()
    return conn


def add_donor(conn, name, phone, blood_group, district, last_donation=None):
    conn.execute(
        "INSERT INTO donors (name, phone, blood_group, district, last_donation)"
        " VALUES (?, ?, ?, ?, ?)",
        (name, phone, blood_group, district, last_donation),
    )
    conn.commit()


def all_donors(conn):
    return pd.read_sql_query("SELECT * FROM donors", conn)
