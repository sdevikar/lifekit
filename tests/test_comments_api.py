"""Card comment threads, coach replies, retry, and reply reactions."""

import json
import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lifekit.db.schema import init_db
from lifekit.serve import comments
from lifekit.serve.server import create_app

BOOK = "b"


@pytest.fixture
def db_path(tmp_path):
    path = str(tmp_path / "comments.db")
    conn = init_db(path)
    conn.execute(
        "INSERT INTO books (id, title, file_path) VALUES (?, 'Book', '/b.pdf')", (BOOK,)
    )
    conn.execute("INSERT INTO runs (id, book_id, stage) VALUES (1, ?, 'items')", (BOOK,))
    conn.execute(
        "INSERT INTO sections (book_id, idx, title, kind) VALUES (?, 0, 'Ch', 'body')",
        (BOOK,),
    )
    conn.execute(
        """INSERT INTO cards (id, book_id, item_key, type, stance, title, quote,
           passage_id, section_idx, position, content, card_ui, content_hash, run_id)
           VALUES ('c1', ?, 'k1', 'practice', 'author_instructs', 'Practice',
                   'q', NULL, 0, 1, '{"purpose": "p", "steps": ["s"]}',
                   'root = FeedCard()', 'h', 1)""",
        (BOOK,),
    )
    conn.commit()
    conn.close()
    return path


@pytest.fixture
def client(db_path):
    app = create_app(db_path=db_path)
    app.config["TESTING"] = True
    return app.test_client()


@pytest.fixture(autouse=True)
def stub_stream(monkeypatch):
    def ok(messages):
        yield "Hello "
        yield "there."

    monkeypatch.setattr(comments, "stream_reply", ok)


def _events(resp):
    events = [
        json.loads(line[5:].strip())
        for line in resp.data.decode().splitlines()
        if line.startswith("data:")
    ]
    resp.close()
    return events


def _drain(resp):
    """Consume a streaming response so its request context closes."""
    resp.get_data()
    resp.close()
    return resp


def _rows(db_path):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM messages ORDER BY id").fetchall()
    conn.close()
    return rows


def test_comment_saved_first(client, db_path):
    resp = client.post("/api/cards/c1/comments", json={"text": "  Did step 2 today.  "})

    assert resp.status_code == 200
    events = _events(resp)
    assert events[0]["comment"]["text"] == "Did step 2 today."
    assert events[0]["comment"]["id"]
    rows = _rows(db_path)
    assert rows[0]["role"] == "user"
    conn = sqlite3.connect(db_path)
    responded = conn.execute(
        "SELECT responded_at FROM card_state WHERE card_id = 'c1'"
    ).fetchone()[0]
    conn.close()
    assert responded is not None
    assert events[-1]["done"] is True
    assert events[-1]["reply"]["role"] == "coach"
    assert events[-1]["reply"]["text"] == "Hello there."


def test_comment_kept_on_failure(client, db_path, monkeypatch):
    def fail(messages):
        yield "partial"
        raise RuntimeError("model down")

    monkeypatch.setattr(comments, "stream_reply", fail)

    resp = client.post("/api/cards/c1/comments", json={"text": "My entry"})

    assert resp.status_code == 200
    events = _events(resp)
    assert events[-1] == {"error": comments.COACH_FAILED}
    rows = _rows(db_path)
    assert [r["role"] for r in rows] == ["user"]
    assert rows[0]["text"] == "My entry"


def test_retry(client, db_path, monkeypatch):
    def fail(messages):
        raise RuntimeError("model down")

    monkeypatch.setattr(comments, "stream_reply", fail)
    _drain(client.post("/api/cards/c1/comments", json={"text": "My entry"}))

    def ok(messages):
        yield "One reply."

    monkeypatch.setattr(comments, "stream_reply", ok)
    resp = client.post("/api/cards/c1/comments/retry")

    assert resp.status_code == 200
    events = _events(resp)
    assert "comment" not in events[0]
    assert events[-1]["done"] is True
    rows = _rows(db_path)
    assert [r["role"] for r in rows] == ["user", "coach"]
    assert rows[1]["text"] == "One reply."


def test_nothing_to_retry(client):
    _drain(client.post("/api/cards/c1/comments", json={"text": "My entry"}))
    assert client.post("/api/cards/c1/comments/retry").status_code == 409


def test_empty_comment(client, db_path):
    assert client.post("/api/cards/c1/comments", json={"text": "   "}).status_code == 400
    assert _rows(db_path) == []


def test_too_long_comment(client, db_path):
    resp = client.post("/api/cards/c1/comments", json={"text": "x" * 8001})
    assert resp.status_code == 413
    assert _rows(db_path) == []


def test_unknown_card(client):
    assert client.post("/api/cards/nope/comments", json={"text": "hi"}).status_code == 404
    assert client.get("/api/cards/nope/comments").status_code == 404


def test_two_posts_one_thread(client, db_path):
    _drain(client.post("/api/cards/c1/comments", json={"text": "First"}))
    _drain(client.post("/api/cards/c1/comments", json={"text": "Second"}))

    conn = sqlite3.connect(db_path)
    threads = conn.execute("SELECT id FROM conversations WHERE card_id = 'c1'").fetchall()
    conn.close()
    assert len(threads) == 1


def test_get_thread(client):
    _drain(client.post("/api/cards/c1/comments", json={"text": "My entry"}))
    data = client.get("/api/cards/c1/comments").get_json()
    assert [m["role"] for m in data["messages"]] == ["user", "coach"]
    assert data["messages"][0]["text"] == "My entry"


def test_react_to_reply(client):
    reply = _events(
        client.post("/api/cards/c1/comments", json={"text": "My entry"})
    )[-1]["reply"]

    resp = client.put(f"/api/messages/{reply['id']}/reaction", json={"value": "dislike"})

    assert resp.status_code == 200
    assert resp.get_json()["reaction"] == "dislike"
    data = client.get("/api/cards/c1/comments").get_json()
    assert data["messages"][-1]["reaction"] == "dislike"


def test_no_reaction_on_own_comment(client):
    user = _events(client.post("/api/cards/c1/comments", json={"text": "My entry"}))[0][
        "comment"
    ]
    resp = client.put(f"/api/messages/{user['id']}/reaction", json={"value": "like"})
    assert resp.status_code == 400


def test_unknown_message_reaction(client):
    assert client.put("/api/messages/999/reaction", json={"value": "like"}).status_code == 404


def test_feed_shows_recent_comments(client, db_path):
    conn = sqlite3.connect(db_path)
    conn.execute(
        """INSERT INTO conversations (id, title, book_id, seed_kind, seed_ref, card_id)
           VALUES ('t1', 'thread', ?, 'card', 'c1', 'c1')""",
        (BOOK,),
    )
    for i in range(5):
        role = "user" if i % 2 == 0 else "coach"
        conn.execute(
            "INSERT INTO messages (conversation_id, role, text) VALUES ('t1', ?, ?)",
            (role, f"m{i}"),
        )
    conn.commit()
    conn.close()

    entry = client.get("/api/feed").get_json()["cards"][0]

    assert entry["comment_count"] == 5
    assert [m["text"] for m in entry["recent"]] == ["m3", "m4"]
    assert entry["answered"] is True
