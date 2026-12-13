"""Card comment threads, coach replies, and reply reactions (card-comments D2, D4).

Plain functions over a sqlite3 connection; `server.py` only wires routes.
"""
from __future__ import annotations

import sqlite3
import uuid

from lifekit.llm import get_provider, resolve_config

MAX_COMMENT = 8000
COACH_FAILED = "The coach could not reply."


def _message(conn: sqlite3.Connection, message_id: int) -> dict:
    row = conn.execute(
        "SELECT id, role, text, reaction, created_at FROM messages WHERE id = ?",
        (message_id,),
    ).fetchone()
    return {
        "id": row[0],
        "role": row[1],
        "text": row[2],
        "reaction": row[3],
        "created_at": row[4],
    }


def card_exists(conn: sqlite3.Connection, card_id: str) -> bool:
    return conn.execute("SELECT 1 FROM cards WHERE id = ?", (card_id,)).fetchone() is not None


def find_thread(conn: sqlite3.Connection, card_id: str) -> str | None:
    row = conn.execute(
        "SELECT id FROM conversations WHERE card_id = ?", (card_id,)
    ).fetchone()
    return row[0] if row else None


def _get_or_create_thread(conn: sqlite3.Connection, card) -> str:
    conn.execute(
        """INSERT OR IGNORE INTO conversations
           (id, title, book_id, seed_kind, seed_ref, card_id)
           VALUES (?, ?, ?, 'card', ?, ?)""",
        (uuid.uuid4().hex[:12], card[2], card[1], card[0], card[0]),
    )
    return conn.execute(
        "SELECT id FROM conversations WHERE card_id = ?", (card[0],)
    ).fetchone()[0]


def add_comment(conn: sqlite3.Connection, card_id: str, text: str) -> tuple[str, dict]:
    """Store the comment, mark the card responded, return (thread_id, message)."""
    if len(text) > MAX_COMMENT:
        raise ValueError("comment too long")
    card = conn.execute(
        "SELECT id, book_id, title FROM cards WHERE id = ?", (card_id,)
    ).fetchone()
    if card is None:
        raise LookupError(card_id)
    thread_id = _get_or_create_thread(conn, card)
    with conn:
        cur = conn.execute(
            "INSERT INTO messages (conversation_id, role, text) VALUES (?, 'user', ?)",
            (thread_id, text),
        )
        conn.execute(
            """INSERT INTO card_state (card_id, responded_at, updated_at)
               VALUES (?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
               ON CONFLICT(card_id) DO UPDATE SET
                   responded_at = COALESCE(card_state.responded_at, CURRENT_TIMESTAMP),
                   updated_at = CURRENT_TIMESTAMP""",
            (card_id,),
        )
    return thread_id, _message(conn, cur.lastrowid)


def thread_messages(conn: sqlite3.Connection, thread_id: str) -> list[dict]:
    rows = conn.execute(
        """SELECT id, role, text, reaction, created_at FROM messages
           WHERE conversation_id = ? ORDER BY id""",
        (thread_id,),
    ).fetchall()
    return [
        {"id": r[0], "role": r[1], "text": r[2], "reaction": r[3], "created_at": r[4]}
        for r in rows
    ]


def unanswered_comment(conn: sqlite3.Connection, thread_id: str) -> dict | None:
    """The last user comment with no coach message after it."""
    row = conn.execute(
        """SELECT id FROM messages m
           WHERE m.conversation_id = ? AND m.role = 'user'
             AND NOT EXISTS (
                 SELECT 1 FROM messages r
                 WHERE r.conversation_id = m.conversation_id
                   AND r.role = 'coach' AND r.id > m.id
             )
           ORDER BY m.id DESC LIMIT 1""",
        (thread_id,),
    ).fetchone()
    return _message(conn, row[0]) if row else None


def store_reply(conn: sqlite3.Connection, thread_id: str, text: str) -> dict:
    with conn:
        cur = conn.execute(
            "INSERT INTO messages (conversation_id, role, text) VALUES (?, 'coach', ?)",
            (thread_id, text),
        )
    return _message(conn, cur.lastrowid)


def set_reaction(conn: sqlite3.Connection, message_id: int, value: str | None) -> str | None:
    """Set like, dislike, or none on a coach reply.

    Raises ValueError for a bad value or a user message, LookupError when the
    message is unknown.
    """
    if value not in ("like", "dislike", None):
        raise ValueError(f"bad reaction: {value!r}")
    row = conn.execute("SELECT role FROM messages WHERE id = ?", (message_id,)).fetchone()
    if row is None:
        raise LookupError(message_id)
    if row[0] != "coach":
        raise ValueError("reactions are for coach replies only")
    with conn:
        conn.execute("UPDATE messages SET reaction = ? WHERE id = ?", (value, message_id))
    return value


def stream_reply(messages: list[dict]):
    """Yield the coach reply for a built prompt (one model call)."""
    cfg = resolve_config()
    provider = get_provider(cfg)
    yield from provider.chat_stream(model=cfg.model, messages=messages, temperature=0.1)
