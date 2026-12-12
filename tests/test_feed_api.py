"""Tests for the feed API: /api/feed and the reaction route."""

import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lifekit.db.schema import init_db
from lifekit.serve.server import FeedAPI, create_app

BOOK_ID = "dyl"


def _card(conn, position, card_type="insight"):
    conn.execute(
        """INSERT INTO cards (id, book_id, item_key, type, stance, title, quote,
           section_idx, position, content, card_ui, content_hash, run_id)
           VALUES (?, ?, ?, ?, 'author_states', ?, 'q', 0, ?, '{}',
                   'root = FeedCard("insight", [])', 'h', 1)""",
        (f"c{position}", BOOK_ID, f"k{position}", card_type, f"Card {position}",
         position),
    )


@pytest.fixture
def db_path(tmp_path):
    p = str(tmp_path / "feed.db")
    conn = init_db(p)
    conn.execute(
        "INSERT INTO books (id, title, author, file_path, chunk_count) "
        "VALUES (?, ?, ?, ?, ?)",
        (BOOK_ID, "Designing Your Life", "Burnett & Evans", "/fake/dyl.pdf", 0),
    )
    conn.execute("INSERT INTO runs (id, book_id, stage) VALUES (1, ?, 'items')", (BOOK_ID,))
    for position, card_type in [(1, "insight"), (2, "habit"), (3, "question")]:
        _card(conn, position, card_type)
    conn.commit()
    conn.close()
    return p


@pytest.fixture
def client(db_path):
    app = create_app(db_path=db_path)
    app.config["TESTING"] = True
    return app.test_client()


class TestFeed:
    def test_get_feed(self, client):
        resp = client.get("/api/feed")
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["book"] == {"id": BOOK_ID, "title": "Designing Your Life"}
        assert data["total"] == 3
        assert [c["position"] for c in data["cards"]] == [1, 2, 3]
        first = data["cards"][0]
        assert first["reaction"] is None
        assert first["comment_hint"] == "What do you make of this?"
        assert data["prev_cursor"] is None

    def test_paging_params(self, client):
        resp = client.get("/api/feed?after=1")
        assert resp.status_code == 200
        assert [c["position"] for c in resp.get_json()["cards"]] == [2, 3]

    @pytest.mark.parametrize("param", ["after", "before"])
    def test_non_numeric_cursor(self, client, param):
        resp = client.get(f"/api/feed?{param}=abc")
        assert resp.status_code == 400
        assert resp.get_json()["error"] == "after and before must be integers"

    def test_empty_book(self, client, db_path):
        conn = sqlite3.connect(db_path)
        conn.execute("DELETE FROM cards")
        conn.commit()
        conn.close()

        resp = client.get("/api/feed")
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["book"] is None
        assert data["cards"] == []

    def test_unknown_book(self, client):
        resp = client.get("/api/feed?book_id=nope")
        assert resp.status_code == 404

    def test_reaction_round_trip(self, client):
        resp = client.put("/api/cards/c1/reaction", json={"value": "like"})
        assert resp.status_code == 200
        assert resp.get_json()["reaction"] == "like"

        data = client.get("/api/feed").get_json()
        assert data["cards"][0]["reaction"] == "like"

        resp = client.put("/api/cards/c1/reaction", json={"value": None})
        assert resp.status_code == 200
        assert resp.get_json()["reaction"] is None

    def test_dislike_leaves_feed(self, client):
        client.put("/api/cards/c2/reaction", json={"value": "dislike"})

        data = client.get("/api/feed").get_json()
        assert [c["position"] for c in data["cards"]] == [1, 3]
        assert data["total"] == 2

    def test_bad_reaction_value(self, client):
        resp = client.put("/api/cards/c1/reaction", json={"value": "love"})
        assert resp.status_code == 400

        data = client.get("/api/feed").get_json()
        assert data["cards"][0]["reaction"] is None

    def test_unknown_card(self, client):
        resp = client.put("/api/cards/nope/reaction", json={"value": "like"})
        assert resp.status_code == 404


class TestBriefingRemoved:
    def test_old_briefing_endpoint(self, client):
        assert client.get("/api/briefing/today").status_code == 404

    def test_old_completion_endpoint(self, client):
        assert client.post("/api/completions", json={"exercise_id": 1}).status_code == 404

    def test_old_idea_signal_endpoint(self, client):
        assert client.post("/api/idea-signals", json={}).status_code == 404


class TestSchema:
    def test_migrations_are_idempotent(self, tmp_path):
        p = str(tmp_path / "idem.db")
        init_db(p)
        init_db(p)
        conn = sqlite3.connect(p)
        tables = {r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()}
        conn.close()
        assert {"card_state", "card_events", "cards"} <= tables


class TestLocalhostBinding:
    def test_get_host_returns_loopback(self, db_path):
        srv = FeedAPI(db_path=db_path)
        assert srv.host in ("127.0.0.1", "localhost")

    def test_no_default_book(self, db_path):
        srv = FeedAPI(db_path=db_path)
        assert srv.book_id is None
