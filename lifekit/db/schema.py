"""Database schema initialization — all CREATE TABLE IF NOT EXISTS + FTS5 triggers.

Usage:
    from lifekit.db import init_db, get_connection

    db = init_db(db_path)          # creates tables if missing (idempotent)
    conn = get_connection(db_path)  # returns live sqlite3 connection
"""

import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS books (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    author TEXT,
    file_path TEXT NOT NULL UNIQUE,
    format TEXT,
    content_hash TEXT,
    chunk_count INTEGER DEFAULT 0,
    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS book_chunks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id TEXT NOT NULL REFERENCES books(id),
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    page_number INTEGER NOT NULL,
    UNIQUE(book_id, chunk_index)
);

CREATE VIRTUAL TABLE IF NOT EXISTS book_chunks_fts USING fts5(
    content,
    content_rowid=id
);

CREATE TABLE IF NOT EXISTS chapters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id TEXT NOT NULL,
    idx INTEGER NOT NULL,
    title TEXT NOT NULL,
    page_start INTEGER NOT NULL,
    page_end INTEGER NOT NULL,
    content TEXT NOT NULL,
    UNIQUE(book_id, idx)
);

CREATE TABLE IF NOT EXISTS sections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id TEXT NOT NULL REFERENCES books(id),
    idx INTEGER NOT NULL,
    parent_idx INTEGER,
    depth INTEGER NOT NULL DEFAULT 0,
    title TEXT NOT NULL,
    page_start INTEGER,
    page_end INTEGER,
    kind TEXT NOT NULL DEFAULT 'body',
    UNIQUE(book_id, idx)
);

CREATE TABLE IF NOT EXISTS passages (
    id TEXT PRIMARY KEY,
    book_id TEXT NOT NULL REFERENCES books(id),
    section_idx INTEGER NOT NULL,
    n INTEGER NOT NULL,
    text TEXT NOT NULL,
    char_start INTEGER,
    char_end INTEGER,
    UNIQUE(book_id, section_idx, n)
);

CREATE VIRTUAL TABLE IF NOT EXISTS passages_fts USING fts5(
    text,
    content_rowid=id
);

CREATE TABLE IF NOT EXISTS section_kind_overrides (
    book_id TEXT NOT NULL,
    section_idx INTEGER NOT NULL,
    kind TEXT NOT NULL,
    PRIMARY KEY (book_id, section_idx)
);

CREATE TABLE IF NOT EXISTS cards (
    id TEXT PRIMARY KEY,
    book_id TEXT NOT NULL REFERENCES books(id),
    item_key TEXT NOT NULL,
    type TEXT NOT NULL,
    stance TEXT NOT NULL,
    title TEXT NOT NULL,
    quote TEXT NOT NULL,
    passage_id TEXT,
    section_idx INTEGER NOT NULL,
    position INTEGER NOT NULL,
    content TEXT NOT NULL,
    card_ui TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    prompt_hash TEXT,
    run_id INTEGER NOT NULL REFERENCES runs(id),
    retired_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    card_id TEXT NOT NULL REFERENCES cards(id),
    role TEXT NOT NULL CHECK(role IN ('user', 'coach')),
    text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id TEXT NOT NULL REFERENCES books(id),
    run_id INTEGER NOT NULL REFERENCES runs(id),
    section_idx INTEGER NOT NULL,
    passage_id TEXT REFERENCES passages(id),
    position INTEGER NOT NULL,
    kind TEXT NOT NULL,
    card_type TEXT NOT NULL,
    stance TEXT NOT NULL,
    title TEXT NOT NULL,
    quote TEXT NOT NULL,
    content TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('kept','merged','rejected_invalid','rejected_ungrounded','rejected_not_useful')),
    merged_into INTEGER REFERENCES items(id),
    reason TEXT,
    useful_rating INTEGER,
    fail_codes TEXT,
    item_key TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS items_book_status ON items(book_id, status);

CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id TEXT NOT NULL REFERENCES books(id),
    stage TEXT NOT NULL,
    model TEXT,
    prompt_hash TEXT,
    params TEXT,
    status TEXT NOT NULL DEFAULT 'ok',
    counts TEXT,
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    finished_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS plans (
    id TEXT PRIMARY KEY,
    book_id TEXT NOT NULL REFERENCES books(id),
    user_intent TEXT NOT NULL,
    teaching_method TEXT NOT NULL DEFAULT 'socratic'
        CHECK(teaching_method IN ('auto', 'socratic', 'feynman', 'analogical', 'spaced_recall')),
    duration_weeks INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plan_id TEXT NOT NULL REFERENCES plans(id),
    day_number INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    estimated_minutes INTEGER,
    exercise_type TEXT,
    context_source TEXT,
    status TEXT DEFAULT 'pending' CHECK(status IN ('pending', 'complete', 'skipped')),
    completed_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER NOT NULL REFERENCES tasks(id),
    notes TEXT,
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS exercises (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id TEXT NOT NULL,
    chapter_idx INTEGER,
    chapter_title TEXT NOT NULL,
    title TEXT NOT NULL,
    purpose TEXT NOT NULL,
    steps TEXT NOT NULL,  -- JSON list
    materials TEXT NOT NULL DEFAULT '[]',  -- JSON list
    source_quote TEXT NOT NULL,
    extra_quotes TEXT NOT NULL DEFAULT '[]',  -- JSON list of merged quotes
    UNIQUE(book_id, title)
);

CREATE TABLE IF NOT EXISTS key_ideas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id TEXT NOT NULL,
    chapter_idx INTEGER,
    idea TEXT NOT NULL,
    UNIQUE(book_id, chapter_idx, idea)
);

CREATE TABLE IF NOT EXISTS dedupe_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id TEXT NOT NULL,
    kept_exercise_id INTEGER NOT NULL REFERENCES exercises(id),
    merged_exercise_title TEXT NOT NULL,
    merged_source_quote TEXT,
    reason TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS validation_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id TEXT NOT NULL,
    exercise_id INTEGER REFERENCES exercises(id),
    check_type TEXT NOT NULL,
    passed BOOLEAN,  -- NULL = check skipped (e.g. no chapter text available)
    detail TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS judge_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id TEXT NOT NULL,
    exercise_id INTEGER NOT NULL REFERENCES exercises(id),
    score INTEGER,
    rationale TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS completions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exercise_id INTEGER NOT NULL REFERENCES exercises(id),
    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS idea_signals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    idea_id INTEGER NOT NULL REFERENCES key_ideas(id),
    remembered BOOLEAN NOT NULL,
    signal_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS fsrs_cards (
    exercise_id INTEGER PRIMARY KEY REFERENCES exercises(id),
    card_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS conversations (
    id TEXT PRIMARY KEY,
    title TEXT,
    book_id TEXT NOT NULL,
    seed_kind TEXT NOT NULL CHECK(seed_kind IN ('card', 'composer')),
    seed_ref TEXT,  -- exercise_id | idea_id | NULL (composer)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id TEXT NOT NULL REFERENCES conversations(id),
    role TEXT NOT NULL CHECK(role IN ('user', 'coach')),
    text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- User state lives outside `cards` so a pipeline run never touches it (feed-v1 D1).
CREATE TABLE IF NOT EXISTS card_state (
    card_id TEXT PRIMARY KEY,            -- cards.id; no FK so state survives a cards rebuild
    reaction TEXT CHECK(reaction IN ('like','dislike')),   -- NULL = none
    responded_at TIMESTAMP,              -- first reaction or comment; NULL = never
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS card_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    card_id TEXT NOT NULL,
    kind TEXT NOT NULL CHECK(kind IN ('reaction')),
    value TEXT,                          -- like | dislike | NULL
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TRIGGER IF NOT EXISTS conversations_touch
AFTER UPDATE ON conversations
BEGIN
    UPDATE conversations SET updated_at = CURRENT_TIMESTAMP
    WHERE id = new.id;
END;

CREATE TRIGGER IF NOT EXISTS messages_touch_conversation
AFTER INSERT ON messages
BEGIN
    UPDATE conversations SET updated_at = CURRENT_TIMESTAMP
    WHERE id = new.conversation_id;
END;
"""


# Dropped and recreated on every init_db(), so existing databases get the fix.
TRIGGERS = """
DROP TRIGGER IF EXISTS book_chunks_ai;
DROP TRIGGER IF EXISTS book_chunks_au;
DROP TRIGGER IF EXISTS book_chunks_ad;
CREATE TRIGGER book_chunks_ai AFTER INSERT ON book_chunks BEGIN
    INSERT INTO book_chunks_fts(rowid, content) VALUES (new.rowid, new.content);
END;
CREATE TRIGGER book_chunks_au AFTER UPDATE ON book_chunks BEGIN
    DELETE FROM book_chunks_fts WHERE rowid = old.rowid;
    INSERT INTO book_chunks_fts(rowid, content) VALUES (new.rowid, new.content);
END;
CREATE TRIGGER book_chunks_ad AFTER DELETE ON book_chunks BEGIN
    DELETE FROM book_chunks_fts WHERE rowid = old.rowid;
END;

DROP TRIGGER IF EXISTS passages_ai;
DROP TRIGGER IF EXISTS passages_au;
DROP TRIGGER IF EXISTS passages_ad;
CREATE TRIGGER passages_ai AFTER INSERT ON passages BEGIN
    INSERT INTO passages_fts(rowid, text) VALUES (new.rowid, new.text);
END;
CREATE TRIGGER passages_au AFTER UPDATE ON passages BEGIN
    DELETE FROM passages_fts WHERE rowid = old.rowid;
    INSERT INTO passages_fts(rowid, text) VALUES (new.rowid, new.text);
END;
CREATE TRIGGER passages_ad AFTER DELETE ON passages BEGIN
    DELETE FROM passages_fts WHERE rowid = old.rowid;
END;

DROP TRIGGER IF EXISTS passages_section_fk;
CREATE TRIGGER passages_section_fk BEFORE INSERT ON passages
WHEN NOT EXISTS (
    SELECT 1 FROM sections WHERE book_id = new.book_id AND idx = new.section_idx
)
BEGIN
    SELECT RAISE(ABORT, 'passages: no section for (book_id, section_idx)');
END;

DROP TRIGGER IF EXISTS items_section_fk;
CREATE TRIGGER items_section_fk BEFORE INSERT ON items
WHEN NOT EXISTS (
    SELECT 1 FROM sections WHERE book_id = new.book_id AND idx = new.section_idx
)
BEGIN
    SELECT RAISE(ABORT, 'items: no section for (book_id, section_idx)');
END;
"""


def init_db(db_path: str | Path | None = None) -> sqlite3.Connection:
    """Create database and apply schema. Idempotent — safe to call multiple times."""
    if db_path is None:
        db_dir = Path.home() / ".lifekit"
        db_dir.mkdir(parents=True, exist_ok=True)
        db_path = db_dir / "lifekit.db"
    else:
        db_path = Path(db_path)
    
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    conn.executescript(TRIGGERS)
    _migrate_validation_log_nullable_passed(conn)
    _migrate_cards_v1(conn)
    _migrate_card_threads(conn)
    conn.execute(
        "CREATE INDEX IF NOT EXISTS cards_feed ON cards(book_id, retired_at, position)"
    )
    conn.commit()
    return conn


def _migrate_validation_log_nullable_passed(conn: sqlite3.Connection) -> None:
    """Allow NULL in validation_log.passed (NULL = check skipped).

    Databases created before this change have passed BOOLEAN NOT NULL.
    Migrate in place, preserving existing rows and ids.
    """
    cols = {
        r[1]: r[3]
        for r in conn.execute("PRAGMA table_info(validation_log)").fetchall()
    }
    if not cols.get("passed"):  # already nullable (or table missing)
        return
    fk_was_on = conn.execute("PRAGMA foreign_keys").fetchone()[0]
    conn.execute("PRAGMA foreign_keys = OFF")
    try:
        conn.executescript("""
        ALTER TABLE validation_log RENAME TO validation_log_v1;
        CREATE TABLE validation_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id TEXT NOT NULL,
            exercise_id INTEGER REFERENCES exercises(id),
            check_type TEXT NOT NULL,
            passed BOOLEAN,
            detail TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        INSERT INTO validation_log
            (id, book_id, exercise_id, check_type, passed, detail, created_at)
            SELECT id, book_id, exercise_id, check_type, passed, detail, created_at
            FROM validation_log_v1;
        DROP TABLE validation_log_v1;
        """)
    finally:
        conn.execute(f"PRAGMA foreign_keys = {'ON' if fk_was_on else 'OFF'}")


def _migrate_cards_v1(conn: sqlite3.Connection) -> None:
    """Replace the scaffold `cards` table with the v1 columns in place.

    Databases created before card-generation have the old stub table. The table
    is empty everywhere today, but copy its rows rather than drop them.
    Guarded on `item_key`, so fresh and migrated databases are untouched.
    `comments` references cards(id), so foreign keys stay off during the swap.
    """
    cols = {r[1] for r in conn.execute("PRAGMA table_info(cards)").fetchall()}
    if "item_key" in cols:
        return
    fk_was_on = conn.execute("PRAGMA foreign_keys").fetchone()[0]
    conn.execute("PRAGMA foreign_keys = OFF")
    try:
        conn.executescript("""
        CREATE TABLE cards_v1 (
            id TEXT PRIMARY KEY,
            book_id TEXT NOT NULL REFERENCES books(id),
            item_key TEXT NOT NULL,
            type TEXT NOT NULL,
            stance TEXT NOT NULL,
            title TEXT NOT NULL,
            quote TEXT NOT NULL,
            passage_id TEXT,
            section_idx INTEGER NOT NULL,
            position INTEGER NOT NULL,
            content TEXT NOT NULL,
            card_ui TEXT NOT NULL,
            content_hash TEXT NOT NULL,
            prompt_hash TEXT,
            run_id INTEGER NOT NULL REFERENCES runs(id),
            retired_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        INSERT INTO cards_v1
            (id, book_id, item_key, type, stance, title, quote, passage_id,
             section_idx, position, content, card_ui, content_hash, prompt_hash,
             run_id, retired_at, created_at, updated_at)
            SELECT id, book_id, '', type, COALESCE(stance, 'author_states'),
                   COALESCE(title, ''), '', NULL, 0, 0, content, '', '', NULL,
                   COALESCE((SELECT MIN(id) FROM runs WHERE runs.book_id = cards.book_id), 0),
                   CURRENT_TIMESTAMP, created_at, CURRENT_TIMESTAMP
            FROM cards;
        DROP TABLE cards;
        ALTER TABLE cards_v1 RENAME TO cards;
        CREATE INDEX IF NOT EXISTS cards_feed ON cards(book_id, retired_at, position);
        """)
    finally:
        conn.execute(f"PRAGMA foreign_keys = {'ON' if fk_was_on else 'OFF'}")


def _migrate_card_threads(conn: sqlite3.Connection) -> None:
    """One comment thread per card, and a reaction on coach replies."""
    conv_cols = {r[1] for r in conn.execute("PRAGMA table_info(conversations)").fetchall()}
    if "card_id" not in conv_cols:
        conn.execute("ALTER TABLE conversations ADD COLUMN card_id TEXT")
    conn.execute(
        """CREATE UNIQUE INDEX IF NOT EXISTS conversations_card
           ON conversations(card_id) WHERE card_id IS NOT NULL"""
    )
    msg_cols = {r[1] for r in conn.execute("PRAGMA table_info(messages)").fetchall()}
    if "reaction" not in msg_cols:
        conn.execute(
            """ALTER TABLE messages ADD COLUMN reaction TEXT
               CHECK(reaction IN ('like','dislike'))"""
        )


# Module-level singleton for convenience
_db_conn = None

def get_connection(db_path: str | Path | None = None) -> sqlite3.Connection:
    """Return a live connection, initializing if needed."""
    global _db_conn
    if _db_conn is None:
        _db_conn = init_db(db_path)
    return _db_conn


if __name__ == "__main__":
    db = init_db()
    print(f"Database initialized at {db_path}")
    
    # Verify tables
    cur = db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    for row in cur.fetchall():
        print(f"  Table: {row[0]}")
