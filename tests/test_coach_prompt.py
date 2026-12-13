"""Coach prompt and grounding for card comments (card-comments D3)."""

import json
import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lifekit.cards.types import spec
from lifekit.db.schema import init_db
from lifekit.serve.coach import CONTEXT_LIMIT, build_messages

ATOMIC = "atomic"
DYL = "dyl"


@pytest.fixture
def db(tmp_path):
    path = str(tmp_path / "coach.db")
    conn = init_db(path)
    conn.execute(
        "INSERT INTO books (id, title, file_path) VALUES (?, 'Atomic Habits', '/a.pdf')",
        (ATOMIC,),
    )
    conn.execute(
        "INSERT INTO books (id, title, file_path) VALUES (?, 'Designing Your Life', '/d.pdf')",
        (DYL,),
    )
    conn.execute("INSERT INTO runs (id, book_id, stage) VALUES (1, ?, 'items')", (ATOMIC,))
    conn.execute(
        "INSERT INTO sections (book_id, idx, title, kind) VALUES (?, 0, 'Chapter A', 'body')",
        (ATOMIC,),
    )
    conn.execute(
        "INSERT INTO sections (book_id, idx, title, kind) VALUES (?, 0, 'Chapter D', 'body')",
        (DYL,),
    )
    for n, text in [(6, "neighbor six"), (7, "neighbor seven"), (8, "neighbor eight")]:
        conn.execute(
            """INSERT INTO passages (id, book_id, section_idx, n, text)
               VALUES (?, ?, 0, ?, ?)""",
            (f"{ATOMIC}:0:{n}", ATOMIC, n, text),
        )
    conn.execute(
        """INSERT INTO passages (id, book_id, section_idx, n, text)
           VALUES ('dyl:0:0', ?, 0, 0, 'sharedtopic in dyl')""",
        (DYL,),
    )
    conn.execute(
        """INSERT INTO cards (id, book_id, item_key, type, stance, title, quote,
           passage_id, section_idx, position, content, card_ui, content_hash, run_id)
           VALUES ('c1', ?, 'k1', 'reflect', 'author_instructs', 'A prompt',
                   'The book quote', 'atomic:0:7', 0, 1,
                   '{"prompt": "What did you notice?"}', 'root = FeedCard()', 'h', 1)""",
        (ATOMIC,),
    )
    conn.commit()
    return conn


def _thread(conn, user_text, coach_text=None):
    conn.execute(
        """INSERT INTO conversations (id, title, book_id, seed_kind, seed_ref, card_id)
           VALUES ('t1', 'thread', ?, 'card', 'c1', 'c1')""",
        (ATOMIC,),
    )
    conn.execute(
        "INSERT INTO messages (conversation_id, role, text) VALUES ('t1', 'user', ?)",
        (user_text,),
    )
    if coach_text is not None:
        conn.execute(
            "INSERT INTO messages (conversation_id, role, text) VALUES ('t1', 'coach', ?)",
            (coach_text,),
        )
    conn.commit()


def test_type_instruction_in_prompt(db):
    _thread(db, "What did you notice?")
    system = build_messages(db, "c1", "t1")[0]["content"]
    assert spec("reflect").coach_instruction in system


def test_grounded_in_the_cards_book(db):
    db.execute(
        """INSERT INTO passages (id, book_id, section_idx, n, text)
           VALUES ('atomic:0:9', ?, 0, 9, 'sharedtopic in atomic')""",
        (ATOMIC,),
    )
    _thread(db, "sharedtopic?")
    system = build_messages(db, "c1", "t1")[0]["content"]
    assert "sharedtopic in atomic" in system
    assert "sharedtopic in dyl" not in system


def test_neighbor_passages(db):
    _thread(db, "zzzunique")
    system = build_messages(db, "c1", "t1")[0]["content"]
    assert "neighbor six" in system
    assert "neighbor seven" in system
    assert "neighbor eight" in system


def test_missing_passage_uses_the_quote(db):
    db.execute("UPDATE cards SET passage_id = 'gone' WHERE id = 'c1'")
    _thread(db, "zzzunique")
    system = build_messages(db, "c1", "t1")[0]["content"]
    assert "The book quote" in system


def test_no_duplicate_message(db):
    _thread(db, "Why does this matter?", "Because it does.")
    messages = build_messages(db, "c1", "t1")
    text = "\n".join(m["content"] for m in messages)
    assert text.count("Why does this matter?") == 1


def test_context_cap(db):
    db.execute(
        "UPDATE cards SET content = ? WHERE id = 'c1'",
        (json.dumps({"body": "x" * 9000}),),
    )
    _thread(db, "zzzunique")
    system = build_messages(db, "c1", "t1")[0]["content"]
    context = system.split("Book context:\n", 1)[1]
    assert len(context) <= CONTEXT_LIMIT


def test_unknown_card(db):
    with pytest.raises(LookupError):
        build_messages(db, "nope", "t1")
