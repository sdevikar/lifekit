"""The cards stage: kept items, questions, reuse, retirement, and summary."""
import json
import os
import sqlite3
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from lifekit.cards.stage import run_cards_stage, summary_line
from lifekit.db.schema import init_db


class StubProvider:
    def __init__(self, payloads=()):
        self.payloads = list(payloads)
        self.calls = 0

    def chat_json_schema(self, *, model, messages, json_schema, temperature):
        self.calls += 1
        if not self.payloads:
            raise AssertionError("unexpected model call")
        payload = self.payloads.pop(0)
        return payload if isinstance(payload, str) else json.dumps(payload)


def _item(conn, *, card_type, title, quote, content, section_idx, position,
          status="kept", rating=5, key):
    conn.execute(
        """INSERT INTO items (book_id, run_id, section_idx, passage_id, position,
           kind, card_type, stance, title, quote, content, status, useful_rating, item_key)
           VALUES ('b', 1, ?, NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (section_idx, position, "idea" if card_type == "insight" else "exercise",
         card_type, "author_states" if card_type == "insight" else "author_instructs",
         title, quote, json.dumps(content), status, rating, key),
    )


def _make_db(sections=2):
    db = os.path.join(tempfile.mkdtemp(), "t.db")
    conn = init_db(db)
    conn.execute("INSERT INTO books (id, title, file_path, format) VALUES ('b','Book','/tmp/b.pdf','pdf')")
    conn.execute("INSERT INTO runs (id, book_id, stage) VALUES (1,'b','items')")
    for idx in range(sections):
        conn.execute(
            "INSERT INTO sections (book_id, idx, parent_idx, depth, title, kind) "
            "VALUES ('b', ?, NULL, 0, ?, 'body')",
            (idx, f"{idx + 1}. Chapter {idx + 1}"),
        )
    _item(conn, card_type="insight", title="Idea A", quote="Quote A",
          content={"body": "Body A", "why_it_matters": "Why A"},
          section_idx=0, position=1000, rating=5, key="k1")
    _item(conn, card_type="practice", title="Practice A", quote="Practice quote",
          content={"purpose": "Purpose", "steps": ["One", "Two"]},
          section_idx=0, position=2000, key="k2")
    _item(conn, card_type="practice", title="Rejected", quote="Rejected quote",
          content={"purpose": "P", "steps": ["One"]},
          section_idx=0, position=3000, status="rejected_not_useful", key="k3")
    if sections > 1:
        _item(conn, card_type="insight", title="Idea B", quote="Quote B",
              content={"body": "Body B", "why_it_matters": "Why B"},
              section_idx=1, position=1001000, rating=4, key="k4")
    conn.commit()
    conn.close()
    return db


def _question_payloads(n):
    return [{"question": f"Question {i}?", "author_answer": "Answer."} for i in range(n)]


def _cards(db):
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM cards ORDER BY position").fetchall()
    conn.close()
    return rows


def test_kept_items_become_cards_and_rejected_stay_out():
    db = _make_db()
    run_cards_stage(db, "b", provider=StubProvider(_question_payloads(2)), model="m")
    rows = _cards(db)
    titles = {r["title"] for r in rows}
    assert "Idea A" in titles and "Practice A" in titles
    assert "Rejected" not in titles
    assert sum(1 for r in rows if r["type"] == "question") == 2
    assert all(r["card_ui"].startswith('root = FeedCard(') for r in rows)


def test_question_card_uses_highest_rated_item_and_reuses_on_rerun():
    db = _make_db()
    first = StubProvider(_question_payloads(2))
    run_cards_stage(db, "b", provider=first, model="m")
    assert first.calls == 2
    questions = [r for r in _cards(db) if r["type"] == "question"]
    assert {"Quote A", "Quote B"} == {r["quote"] for r in questions}
    assert all(r["stance"] == "inferred" for r in questions)

    second = StubProvider()
    run_cards_stage(db, "b", provider=second, model="m")
    assert second.calls == 0
    conn = sqlite3.connect(db)
    stats = json.loads(conn.execute(
        "SELECT counts FROM runs WHERE stage='cards' ORDER BY id DESC LIMIT 1"
    ).fetchone()[0])
    conn.close()
    assert stats["reused"] == 2


def test_question_failure_after_three_tries_makes_no_card():
    db = _make_db(sections=1)
    prov = StubProvider(["{}", "{}", "{}"])
    run_cards_stage(db, "b", provider=prov, model="m")
    assert prov.calls == 3
    assert not [r for r in _cards(db) if r["type"] == "question"]
    conn = sqlite3.connect(db)
    stats = json.loads(conn.execute(
        "SELECT counts FROM runs WHERE stage='cards' ORDER BY id DESC LIMIT 1"
    ).fetchone()[0])
    conn.close()
    assert stats["failed"] == 1
    assert stats["question_failures"][0]["item_key"] == "k1"


def test_missing_card_is_retired_and_user_state_survives():
    db = _make_db()
    run_cards_stage(db, "b", provider=StubProvider(_question_payloads(2)), model="m")
    idea = next(r for r in _cards(db) if r["title"] == "Idea A")
    conn = sqlite3.connect(db)
    conn.execute("INSERT INTO comments (card_id, role, text) VALUES (?, 'user', 'Mine')",
                 (idea["id"],))
    conn.execute("UPDATE items SET status='merged' WHERE item_key='k1'")
    conn.commit()
    conn.close()

    run_cards_stage(db, "b", provider=StubProvider(), model="m")
    retired = {r["id"]: r for r in _cards(db) if r["id"] == idea["id"]}
    assert retired[idea["id"]]["retired_at"] is not None
    conn = sqlite3.connect(db)
    assert conn.execute("SELECT COUNT(*) FROM comments WHERE card_id=?", (idea["id"],)).fetchone()[0] == 1
    conn.close()


def test_force_regenerates_every_question():
    db = _make_db()
    run_cards_stage(db, "b", provider=StubProvider(_question_payloads(2)), model="m")
    forced = StubProvider(_question_payloads(2))
    run_cards_stage(db, "b", provider=forced, model="m", force=True)
    assert forced.calls == 2
    conn = sqlite3.connect(db)
    stats = json.loads(conn.execute(
        "SELECT counts FROM runs WHERE stage='cards' ORDER BY id DESC LIMIT 1"
    ).fetchone()[0])
    conn.close()
    assert stats["reused"] == 0


def test_summary_line():
    line = summary_line({
        "cards": 2, "retired": 3, "collided": 0,
        "type": {"insight": 1, "question": 1},
        "questions": 4, "reused": 1, "failed": 2, "model_calls": 5,
        "question_failures": [],
    })
    assert "cards 2" in line
    assert "retired 3" in line
    assert "questions 4 (reused 1, failed 2)" in line
    assert "model calls 5" in line
    assert "insight 1" in line
