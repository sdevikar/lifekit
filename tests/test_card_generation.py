"""Stable ids, source choice, and reading order for card generation."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from lifekit.cards.generate import (
    assign_positions,
    card_id,
    chapter_locator,
    content_hash,
    item_cards,
    make_question_card,
    normalize_ws,
    question_sources,
)


def _item(**over):
    row = {
        "book_id": "b",
        "card_type": "insight",
        "stance": "author_states",
        "title": "Title",
        "quote": "Quote",
        "passage_id": "p1",
        "section_idx": 0,
        "position": 1000,
        "item_key": "key",
        "content": json.dumps({"body": "Body", "why_it_matters": "Why"}),
        "useful_rating": 5,
    }
    row.update(over)
    return row


def test_id_is_stable_and_normalized():
    assert normalize_ws("  Some\n  quote ") == "Some quote"
    assert card_id("b", "insight", "  Some   Quote ") == card_id(
        "b", "insight", "some quote"
    )
    assert card_id("b", "insight", "q") != card_id("b", "practice", "q")


def test_content_hash_changes_with_content():
    a = content_hash({"body": "A"}, "T", "Q")
    assert a == content_hash({"body": "A"}, "T", "Q")
    assert a != content_hash({"body": "B"}, "T", "Q")


def test_chapter_locator():
    assert chapter_locator("2. Building a Compass") == "Chapter 2 · Building a Compass"
    assert chapter_locator("Introduction: Life by Design") == "Introduction: Life by Design"


def test_item_cards_keep_one_per_id_and_count_collisions():
    rows = [
        _item(quote="Same", position=1000),
        _item(quote=" same ", position=2000),
        _item(card_type="practice", quote="Practice", position=3000,
              content=json.dumps({"purpose": "P", "steps": ["One"]})),
    ]
    cards, collisions = item_cards(rows, "Book", {0: "1. One"})
    assert collisions == 1
    assert len(cards) == 2
    practice = next(c for c in cards if c["type"] == "practice")
    assert practice["content"]["steps"] == ["One"]
    assert practice["label"] == "Book"
    assert practice["locator"] == "Chapter 1 · One"


def test_question_source_is_highest_rated_then_lowest_position():
    rows = [
        _item(quote="A", position=1000, section_idx=0, useful_rating=4),
        _item(quote="B", position=2000, section_idx=0, useful_rating=5),
        _item(quote="C", position=1001000, section_idx=1, useful_rating=5),
        _item(quote="D", position=1002000, section_idx=1, useful_rating=5),
        _item(quote="E", position=1003000, section_idx=1, card_type="practice"),
    ]
    assert [s["quote"] for s in question_sources(rows)] == ["B", "C"]


def test_question_position_follows_its_chapter():
    rows = [
        _item(quote="A", position=1000, section_idx=0),
        _item(quote="B", position=2000, section_idx=0),
        _item(quote="C", position=1001000, section_idx=1),
    ]
    cards, _ = item_cards(rows, "Book", {0: "1. One", 1: "2. Two"})
    source = question_sources(rows)[0]
    question = make_question_card(
        source, {"question": "Q?", "author_answer": "A."},
        {0: "1. One"},
    )
    ordered = assign_positions(cards + [question])
    assert question["label"] == "LifeKit question"
    assert [c["position"] for c in ordered] == [1, 2, 3, 4]
    assert ordered[2]["type"] == "question"
    assert ordered[2]["section_idx"] == 0
    assert ordered[3]["section_idx"] == 1
