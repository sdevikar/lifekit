"""The cards scaffold table is replaced in place, without losing rows."""
import os
import sqlite3
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from lifekit.db.schema import init_db


def test_old_cards_table_is_migrated_and_idempotent():
    db = os.path.join(tempfile.mkdtemp(), "t.db")
    conn = sqlite3.connect(db)
    conn.executescript("""
    CREATE TABLE books (
        id TEXT PRIMARY KEY, title TEXT NOT NULL, file_path TEXT NOT NULL UNIQUE
    );
    CREATE TABLE cards (
        id TEXT PRIMARY KEY,
        book_id TEXT NOT NULL,
        item_id INTEGER,
        type TEXT NOT NULL,
        title TEXT,
        content TEXT NOT NULL,
        stance TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    INSERT INTO books (id, title, file_path) VALUES ('b', 'Book', '/tmp/b.pdf');
    INSERT INTO cards (id, book_id, type, title, content)
        VALUES ('old', 'b', 'insight', 'Old title', '{}');
    """)
    conn.commit()
    conn.close()

    init_db(db)
    init_db(db)
    conn = sqlite3.connect(db)
    cols = {r[1] for r in conn.execute("PRAGMA table_info(cards)")}
    row = conn.execute("SELECT title, type FROM cards WHERE id='old'").fetchone()
    conn.close()
    assert {"item_key", "quote", "card_ui", "content_hash", "run_id"} <= cols
    assert row == ("Old title", "insight")
