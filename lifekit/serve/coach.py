"""Coach prompt and grounding for card comments (card-comments D3).

The prompt is built from the card's own book, its passage and neighbors, and
the top passages_fts hits for the latest comment. Plain functions over a
sqlite3 connection; `comments.py` streams the reply.
"""
from __future__ import annotations

import re
import sqlite3

from lifekit.cards.types import spec
from lifekit.serve.openui_prompt import OPENUI_SYSTEM_PROMPT

CONTEXT_LIMIT = 6000

COACH_RULES = """You are LifeKit's coach, replying to a comment on one card from a book.
Reply to every comment.
Match the comment: for a journal entry or a check-in, a few warm words about what the user wrote and at most one question. For a direct question, give a real answer.
Use only the context below. Quote the book with Quote when it helps.
Never grade the user. On a question card, compare with the author's answer without saying right or wrong."""


def _fts_query(text: str) -> str:
    """Turn free text into a safe FTS5 MATCH expression ("" when empty)."""
    terms = re.findall(r"\w+", text, flags=re.UNICODE)
    return " OR ".join(f'"{t}"' for t in terms if len(t) > 1)


def _card(conn: sqlite3.Connection, card_id: str):
    row = conn.execute(
        """SELECT c.id, c.type, c.title, c.quote, c.passage_id, c.section_idx,
                  c.content, c.book_id, b.title AS book_title,
                  s.title AS section_title
           FROM cards c
           JOIN books b ON b.id = c.book_id
           LEFT JOIN sections s ON s.book_id = c.book_id AND s.idx = c.section_idx
           WHERE c.id = ?""",
        (card_id,),
    ).fetchone()
    if row is None:
        raise LookupError(card_id)
    return row


def _neighbors(conn: sqlite3.Connection, card) -> list[str]:
    """The card's passage and the passages at n - 1 and n + 1 in its section."""
    if not card[4]:
        return []
    anchor = conn.execute(
        "SELECT section_idx, n FROM passages WHERE id = ?", (card[4],)
    ).fetchone()
    if anchor is None:
        return []
    rows = conn.execute(
        """SELECT text FROM passages
           WHERE book_id = ? AND section_idx = ? AND n BETWEEN ? AND ?
           ORDER BY n""",
        (card[7], anchor[0], anchor[1] - 1, anchor[1] + 1),
    ).fetchall()
    return [r[0] for r in rows]


def _fts_hits(conn: sqlite3.Connection, book_id: str, query: str, seen: set[str]) -> list[str]:
    match = _fts_query(query)
    if not match:
        return []
    try:
        rows = conn.execute(
            """SELECT p.text FROM passages_fts
               JOIN passages p ON p.rowid = passages_fts.rowid
               WHERE passages_fts MATCH ? AND p.book_id = ?
               ORDER BY rank LIMIT 10""",
            (match, book_id),
        ).fetchall()
    except sqlite3.OperationalError:
        return []
    hits = []
    for (text,) in rows:
        if text not in seen:
            hits.append(text)
            seen.add(text)
            if len(hits) == 3:
                break
    return hits


def build_messages(conn: sqlite3.Connection, card_id: str, thread_id: str) -> list[dict]:
    """The coach prompt: rules, type instruction, grounded context, thread."""
    card = _card(conn, card_id)
    neighbors = _neighbors(conn, card)
    last_user = conn.execute(
        """SELECT text FROM messages
           WHERE conversation_id = ? AND role = 'user'
           ORDER BY id DESC LIMIT 1""",
        (thread_id,),
    ).fetchone()
    hits = _fts_hits(
        conn, card[7], last_user[0] if last_user else "", set(neighbors)
    )

    base = "\n".join([
        f"Book: {card[8]}",
        f"Chapter: {card[9] or ''}",
        f"Card type: {card[1]}",
        f"Card title: {card[2]}",
        f"Card content: {card[6]}",
        f"Quote: {card[3]}",
    ])
    if neighbors:
        base += "\nPassages around the card:\n" + "\n".join(neighbors)
    if len(base) > CONTEXT_LIMIT:
        base = base[:CONTEXT_LIMIT]

    context = base
    for hit in hits:
        piece = "\nRelated passage:\n" + hit
        if len(context) + len(piece) > CONTEXT_LIMIT:
            break
        context += piece

    system = (
        OPENUI_SYSTEM_PROMPT
        + "\n\n"
        + COACH_RULES
        + "\n"
        + spec(card[1]).coach_instruction
        + "\n\nBook context:\n"
        + context
    )
    history = conn.execute(
        """SELECT role, text FROM messages
           WHERE conversation_id = ? ORDER BY id""",
        (thread_id,),
    ).fetchall()
    return [
        {"role": "system", "content": system},
        *[
            {"role": "assistant" if role == "coach" else "user", "content": text}
            for role, text in history
        ],
    ]
