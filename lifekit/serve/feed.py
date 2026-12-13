"""Card feed queries and reactions (feed-v1 D2, D3).

Plain functions over a sqlite3 connection; `server.py` only wires routes.
"""
from __future__ import annotations

import sqlite3

from lifekit.cards.types import load_card_types

PAGE_SIZE = 20

_ACTIVE_FROM = """
    FROM cards c
    LEFT JOIN card_state s ON s.card_id = c.id
    WHERE c.book_id = ? AND c.retired_at IS NULL
      AND COALESCE(s.reaction, '') != 'dislike'
"""


def default_book(conn: sqlite3.Connection) -> str | None:
    """The book whose cards changed most recently, or None when no cards exist."""
    row = conn.execute(
        "SELECT book_id FROM cards GROUP BY book_id ORDER BY MAX(updated_at) DESC LIMIT 1"
    ).fetchone()
    return row[0] if row else None


def _exists(conn, book_id, sql_tail, position):
    row = conn.execute(
        "SELECT 1 " + _ACTIVE_FROM + sql_tail, (book_id, position)
    ).fetchone()
    return row is not None


def _comment_meta(conn, card_ids: list[str]) -> dict:
    """comment_count, last 2 messages, and answered, for the page's cards."""
    if not card_ids:
        return {}
    marks = ",".join("?" for _ in card_ids)
    rows = conn.execute(
        f"""SELECT conv.card_id, m.id, m.role, m.text, m.reaction, m.created_at,
                   COUNT(*) OVER (PARTITION BY conv.card_id) AS n,
                   ROW_NUMBER() OVER (PARTITION BY conv.card_id ORDER BY m.id DESC) AS rn
            FROM conversations conv
            JOIN messages m ON m.conversation_id = conv.id
            WHERE conv.card_id IN ({marks})""",
        card_ids,
    ).fetchall()
    meta: dict = {}
    for card_id, mid, role, text, reaction, created_at, n, rn in rows:
        entry = meta.setdefault(
            card_id, {"comment_count": n, "recent": [], "answered": False}
        )
        if role == "user":
            entry["answered"] = True
        if rn <= 2:
            entry["recent"].append(
                {
                    "id": mid,
                    "role": role,
                    "text": text,
                    "reaction": reaction,
                    "created_at": created_at,
                }
            )
    for entry in meta.values():
        entry["recent"].reverse()
    return meta


def feed_page(
    conn: sqlite3.Connection,
    book_id: str | None = None,
    after: int | None = None,
    before: int | None = None,
) -> dict | None:
    """One page of the feed. None when `book_id` is given but unknown."""
    book_id = book_id or default_book(conn)
    if book_id is None:
        return {
            "book": None,
            "total": 0,
            "cards": [],
            "prev_cursor": None,
            "next_cursor": None,
        }
    book = conn.execute(
        "SELECT id, title FROM books WHERE id = ?", (book_id,)
    ).fetchone()
    if book is None:
        return None

    total = conn.execute("SELECT COUNT(*) " + _ACTIVE_FROM, (book_id,)).fetchone()[0]

    if after is not None:
        rows = conn.execute(
            "SELECT c.id, c.type, c.title, c.card_ui, c.position, s.reaction "
            + _ACTIVE_FROM
            + " AND c.position > ? ORDER BY c.position LIMIT ?",
            (book_id, after, PAGE_SIZE),
        ).fetchall()
    elif before is not None:
        rows = conn.execute(
            "SELECT c.id, c.type, c.title, c.card_ui, c.position, s.reaction "
            + _ACTIVE_FROM
            + " AND c.position < ? ORDER BY c.position DESC LIMIT ?",
            (book_id, before, PAGE_SIZE),
        ).fetchall()
        rows.reverse()
    else:
        start = conn.execute(
            "SELECT c.position " + _ACTIVE_FROM
            + " AND s.responded_at IS NOT NULL ORDER BY c.position DESC LIMIT 1",
            (book_id,),
        ).fetchone()
        start = start[0] if start else conn.execute(
            "SELECT MIN(c.position) " + _ACTIVE_FROM, (book_id,)
        ).fetchone()[0]
        if start is None:
            rows = []
        else:
            rows = conn.execute(
                "SELECT c.id, c.type, c.title, c.card_ui, c.position, s.reaction "
                + _ACTIVE_FROM
                + " AND c.position >= ? ORDER BY c.position LIMIT ?",
                (book_id, start, PAGE_SIZE),
            ).fetchall()

    hints = load_card_types()
    meta = _comment_meta(conn, [row[0] for row in rows])
    cards = [
        {
            "id": row[0],
            "type": row[1],
            "title": row[2],
            "card_ui": row[3],
            "position": row[4],
            "reaction": row[5],
            "comment_hint": hints[row[1]]["comment_hint"],
            "comment_count": meta.get(row[0], {}).get("comment_count", 0),
            "recent": meta.get(row[0], {}).get("recent", []),
            "answered": meta.get(row[0], {}).get("answered", False),
        }
        for row in rows
    ]

    first = cards[0]["position"] if cards else None
    last = cards[-1]["position"] if cards else None
    return {
        "book": {"id": book[0], "title": book[1]},
        "total": total,
        "cards": cards,
        "prev_cursor": first
        if first is not None and _exists(conn, book_id, "AND c.position < ? LIMIT 1", first)
        else None,
        "next_cursor": last
        if last is not None and _exists(conn, book_id, "AND c.position > ? LIMIT 1", last)
        else None,
    }


def set_reaction(conn: sqlite3.Connection, card_id: str, value: str | None) -> str | None:
    """Store a reaction, mark the card responded, and log the event.

    Raises ValueError for an unknown value and LookupError for an unknown card.
    """
    if value not in ("like", "dislike", None):
        raise ValueError(f"bad reaction: {value!r}")
    if conn.execute("SELECT 1 FROM cards WHERE id = ?", (card_id,)).fetchone() is None:
        raise LookupError(card_id)
    with conn:
        conn.execute(
            """INSERT INTO card_state (card_id, reaction, responded_at, updated_at)
               VALUES (?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
               ON CONFLICT(card_id) DO UPDATE SET
                   reaction = excluded.reaction,
                   responded_at = COALESCE(card_state.responded_at, CURRENT_TIMESTAMP),
                   updated_at = CURRENT_TIMESTAMP""",
            (card_id, value),
        )
        conn.execute(
            "INSERT INTO card_events (card_id, kind, value) VALUES (?, 'reaction', ?)",
            (card_id, value),
        )
    return value
