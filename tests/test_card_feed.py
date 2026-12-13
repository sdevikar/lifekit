"""The card feed: active cards, start point, paging, and reactions."""
import os
import sqlite3
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from lifekit.db.schema import init_db
from lifekit.serve.feed import default_book, feed_page, set_reaction

BOOK = "b"


def _card(conn, position, *, book=BOOK, card_type="insight", title=None,
          retired=False, updated_at=None):
    card_id = f"c{book}{position}"
    conn.execute(
        """INSERT INTO cards (id, book_id, item_key, type, stance, title, quote,
           section_idx, position, content, card_ui, content_hash, run_id,
           retired_at, updated_at)
           VALUES (?, ?, ?, ?, 'author_states', ?, 'q', 0, ?, '{}',
                   'root = FeedCard("insight", [])', 'h', 1, ?, COALESCE(?, CURRENT_TIMESTAMP))""",
        (card_id, book, f"k{book}{position}", card_type, title or f"Card {position}",
         position, "2026-01-01" if retired else None, updated_at),
    )
    return card_id


def _respond(conn, card_id, when="2026-12-01 10:00:00", reaction=None):
    conn.execute(
        "INSERT INTO card_state (card_id, reaction, responded_at) VALUES (?, ?, ?)",
        (card_id, reaction, when),
    )
    conn.commit()


def _make_db(positions=(1, 2, 3), book=BOOK, card_type="insight"):
    db = os.path.join(tempfile.mkdtemp(), "feed.db")
    conn = init_db(db)
    conn.execute(
        "INSERT INTO books (id, title, file_path) VALUES (?, 'Book', '/tmp/b.pdf')",
        (book,),
    )
    conn.execute("INSERT INTO runs (id, book_id, stage) VALUES (1, ?, 'items')", (book,))
    for position in positions:
        _card(conn, position, book=book, card_type=card_type)
    conn.commit()
    return conn


def _positions(page):
    return [card["position"] for card in page["cards"]]


def test_state_tables_exist():
    conn = _make_db(())
    state = {r[1] for r in conn.execute("PRAGMA table_info(card_state)")}
    events = {r[1] for r in conn.execute("PRAGMA table_info(card_events)")}
    assert {"card_id", "reaction", "responded_at", "updated_at"} <= state
    assert {"id", "card_id", "kind", "value", "created_at"} <= events


def test_disliked_and_retired_cards_left_out():
    conn = _make_db([1, 2, 3, 4])
    _respond(conn, "cb2", reaction="dislike")
    conn.execute("UPDATE cards SET retired_at = '2026-01-01' WHERE id = 'cb3'")
    conn.commit()

    page = feed_page(conn)

    assert _positions(page) == [1, 4]
    assert page["total"] == 2


def test_start_where_you_left_off():
    conn = _make_db(range(1, 21))
    _respond(conn, "cb3")
    _respond(conn, "cb12")

    assert _positions(feed_page(conn))[0] == 12


def test_furthest_not_latest():
    conn = _make_db(range(1, 21))
    _respond(conn, "cb12", when="2026-12-01 10:00:00")
    _respond(conn, "cb3", when="2026-12-02 10:00:00")

    assert _positions(feed_page(conn))[0] == 12


def test_no_responses_yet():
    conn = _make_db(range(1, 26))

    assert _positions(feed_page(conn))[0] == 1


def test_second_page():
    conn = _make_db(range(1, 46))

    page = feed_page(conn, after=20)

    assert _positions(page) == list(range(21, 41))
    assert page["next_cursor"] == 40
    assert page["prev_cursor"] == 21
    assert page["total"] == 45


def test_earlier_page():
    conn = _make_db(range(1, 46))

    page = feed_page(conn, before=30)

    assert _positions(page) == list(range(10, 30))
    assert page["prev_cursor"] == 10
    assert page["next_cursor"] == 29


def test_entry_shape():
    conn = _make_db([7], card_type="habit", book=BOOK)

    page = feed_page(conn)

    assert page["book"] == {"id": BOOK, "title": "Book"}
    entry = page["cards"][0]
    assert set(entry) == {
        "id", "type", "title", "card_ui", "position", "reaction", "comment_hint",
        "comment_count", "recent", "answered",
    }
    assert entry["reaction"] is None
    assert entry["comment_hint"] == "How did it go today?"
    assert entry["comment_count"] == 0
    assert entry["recent"] == []
    assert entry["answered"] is False


def test_dislike_and_undo():
    conn = _make_db([1, 2])

    set_reaction(conn, "cb1", "dislike")
    assert _positions(feed_page(conn)) == [2]

    set_reaction(conn, "cb1", None)
    assert _positions(feed_page(conn)) == [1, 2]

    events = [r[0] for r in conn.execute(
        "SELECT value FROM card_events WHERE card_id = 'cb1' ORDER BY id"
    )]
    assert events == ["dislike", None]
    reaction, responded_at = conn.execute(
        "SELECT reaction, responded_at FROM card_state WHERE card_id = 'cb1'"
    ).fetchone()
    assert reaction is None
    assert responded_at is not None


def test_reaction_survives_re_ingest():
    conn = _make_db([1, 2])
    set_reaction(conn, "cb1", "like")

    conn.execute("DELETE FROM cards WHERE id = 'cb1'")
    _card(conn, 1)
    conn.commit()

    entry = next(c for c in feed_page(conn)["cards"] if c["position"] == 1)
    assert entry["reaction"] == "like"


def test_default_book_is_most_recently_changed():
    conn = _make_db([1], book="a")
    conn.execute(
        "INSERT INTO books (id, title, file_path) VALUES ('b', 'Book B', '/tmp/b2.pdf')"
    )
    conn.execute("INSERT INTO runs (id, book_id, stage) VALUES (2, 'b', 'items')")
    _card(conn, 1, book="b", updated_at="2026-12-01 00:00:00")
    conn.execute("UPDATE cards SET updated_at = '2026-01-01 00:00:00' WHERE book_id = 'a'")
    conn.commit()

    assert default_book(conn) == "b"


def test_no_cards_at_all():
    conn = _make_db(())

    assert default_book(conn) is None
    assert feed_page(conn) == {
        "book": None,
        "total": 0,
        "cards": [],
        "prev_cursor": None,
        "next_cursor": None,
    }


def test_unknown_book():
    conn = _make_db([1])

    assert feed_page(conn, book_id="nope") is None


def test_bad_reaction_value():
    conn = _make_db([1])

    with pytest.raises(ValueError):
        set_reaction(conn, "cb1", "love")


def test_unknown_card_reaction():
    conn = _make_db([1])

    with pytest.raises(LookupError):
        set_reaction(conn, "nope", "like")
