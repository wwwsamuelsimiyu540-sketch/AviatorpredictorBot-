import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
for folder in ("backups", "firmware", "logs"):
    (DATA / folder).mkdir(parents=True, exist_ok=True)
DB = DATA / "workshop-local.db"

def init_db():
    with sqlite3.connect(DB) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS repair_notes(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer TEXT NOT NULL,
            phone TEXT,
            model TEXT,
            issue TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")

def add_note(customer, phone, model, issue):
    init_db()
    with sqlite3.connect(DB) as con:
        con.execute("INSERT INTO repair_notes(customer,phone,model,issue) VALUES(?,?,?,?)",
                    (customer, phone, model, issue))
