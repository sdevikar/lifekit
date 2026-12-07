"""Card identity, source choice, and reading order (design D3, D5, D7)."""
from __future__ import annotations

import hashlib
import json
import re
import uuid

# Fixed namespace so card ids are stable across machines and runs.
LIFEKIT_NS = uuid.UUID("b0f0a5f4-6d7a-5c8e-9b1a-2f3c4d5e6f70")


def normalize_ws(text: str) -> str:
    return " ".join(text.split())


def card_id(book_id: str, card_type: str, quote: str) -> str:
    return str(uuid.uuid5(
        LIFEKIT_NS, f"{book_id}|{card_type}|{normalize_ws(quote).lower()}"
    ))


def content_hash(content: dict, title: str, quote: str) -> str:
    payload = json.dumps(content, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(f"{payload}\n{title}\n{quote}".encode()).hexdigest()


def chapter_locator(section_title: str) -> str:
    match = re.match(r"(\d+)\.\s*(.*)", section_title)
    if match:
        return f"Chapter {match.group(1)} · {match.group(2)}"
    return section_title


def _label_and_locator(book_title, section_titles, row):
    section_title = section_titles.get(row["section_idx"], "")
    locator = chapter_locator(section_title) if section_title else ""
    label = "LifeKit question" if row["stance"] == "inferred" else book_title
    return label, locator


def item_cards(rows, book_title, section_titles):
    """One card per kept item. Rows must already be kept and in reading order.

    Two items with the same id keep the lower position; the other is a collision.
    Returns (cards, collision_count).
    """
    cards: dict[str, dict] = {}
    collisions = 0
    for row in sorted(rows, key=lambda r: r["position"]):
        card_type = row["card_type"]
        cid = card_id(row["book_id"], card_type, row["quote"])
        if cid in cards:
            collisions += 1
            continue
        content = json.loads(row["content"] or "{}")
        label, locator = _label_and_locator(book_title, section_titles, row)
        cards[cid] = {
            "id": cid,
            "book_id": row["book_id"],
            "item_key": row["item_key"],
            "type": card_type,
            "stance": row["stance"],
            "title": row["title"],
            "quote": row["quote"],
            "passage_id": row["passage_id"],
            "section_idx": row["section_idx"],
            "position_key": row["position"],
            "content": content,
            "content_hash": content_hash(content, row["title"], row["quote"]),
            "prompt_hash": None,
            "label": label,
            "locator": locator,
        }
    return list(cards.values()), collisions


def question_sources(rows):
    """One kept insight per section: highest rating, then lowest position."""
    ordered = sorted(
        (r for r in rows if r["card_type"] == "insight"),
        key=lambda r: (r["section_idx"], -(r.get("useful_rating") or 0), r["position"]),
    )
    seen = set()
    sources = []
    for row in ordered:
        if row["section_idx"] in seen:
            continue
        seen.add(row["section_idx"])
        sources.append(row)
    return sources


def make_question_card(source, content, section_titles):
    section_title = section_titles.get(source["section_idx"], "")
    locator = chapter_locator(section_title) if section_title else ""
    label = "LifeKit question"
    return {
        "id": card_id(source["book_id"], "question", source["quote"]),
        "book_id": source["book_id"],
        "item_key": source["item_key"],
        "type": "question",
        "stance": "inferred",
        "title": source["title"],
        "quote": source["quote"],
        "passage_id": source["passage_id"],
        "section_idx": source["section_idx"],
        "position_key": source["position"],
        "content": content,
        "content_hash": content_hash(
            json.loads(source["content"] or "{}"), source["title"], source["quote"]
        ),
        "prompt_hash": None,
        "label": label,
        "locator": locator,
    }


def assign_positions(cards):
    """Number cards 1..N; each question follows its chapter's other cards."""
    by_section: dict[int, list[dict]] = {}
    for card in cards:
        by_section.setdefault(card["section_idx"], []).append(card)
    ordered = []
    for section_idx in sorted(by_section):
        section = by_section[section_idx]
        regular = sorted(
            (c for c in section if c["type"] != "question"),
            key=lambda c: c["position_key"],
        )
        questions = sorted(
            (c for c in section if c["type"] == "question"),
            key=lambda c: c["position_key"],
        )
        ordered.extend(regular + questions)
    for position, card in enumerate(ordered, start=1):
        card["position"] = position
    return ordered
