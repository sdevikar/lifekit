"""Window building and extraction call for items."""
from __future__ import annotations

import json
import time
from typing import Any

from lifekit.cards.types import card_type_for
from lifekit.items.config import load_items_config
from lifekit.items.prompts import EXTRACT_SYSTEM, EXTRACT_SCHEMA, prompt_hash as _ph


def build_windows(passages: list[tuple[str, str]], window_chars: int = 6000, overlap: int = 1):
    """passages: list of (passage_id, text) in reading order.
    Returns list of windows, each a list of (passage_id, text)."""
    cfg = load_items_config()
    window_chars = window_chars or cfg["window_chars"]
    overlap = overlap if overlap is not None else cfg["overlap_passages"]
    windows = []
    if not passages:
        return windows
    i = 0
    n = len(passages)
    while i < n:
        # fill window
        chunk = []
        chars = 0
        j = i
        while j < n:
            pid, text = passages[j]
            if chunk and chars + len(text) > window_chars:
                break
            chunk.append((pid, text))
            chars += len(text)
            j += 1
            if not chunk:
                # single long passage rule
                chunk.append((passages[i][0], passages[i][1]))
                j = i + 1
                break
        if not chunk:
            # single long passage
            chunk = [passages[i]]
            j = i + 1
        windows.append(chunk)
        # advance: start next window with last passage of previous
        if j >= n:
            break
        # overlap: next starts at j-1 (last passage included) but ensure progress
        next_start = j - overlap
        if next_start <= i:
            next_start = i + 1
        i = next_start
    return windows


def extract_window(provider, model, temperature, book_title, chapter_title, window):
    """Returns list of candidate dicts."""
    from lifekit.items.prompts import EXTRACT_SYSTEM, EXTRACT_SCHEMA
    text = "\n\n".join(f"[{pid}] {t}" for pid, t in window)
    user = (f"Book: {book_title}\nChapter: {chapter_title}\n\n"
            f"Passages:\n{text}")
    messages = [{"role": "system", "content": EXTRACT_SYSTEM},
                {"role": "user", "content": user}]
    for attempt in range(3):
        try:
            raw = provider.chat_json_schema(model=model, messages=messages,
                                             json_schema=EXTRACT_SCHEMA, temperature=temperature)
            data = json.loads(raw) if raw and raw.strip() else None
        except Exception:
            data = None
        if isinstance(data, dict):
            return data.get("items", []) or []
        if attempt < 2:
            time.sleep(0)
    return []


def validate_candidate(cand: dict) -> tuple[str, list[str]]:
    """Returns (status, errors). status 'ok' if valid else 'rejected_invalid'."""
    kind = cand.get("kind")
    ct = card_type_for(kind)
    if ct is None:
        return "rejected_invalid", [f"unknown kind {kind}"]
    stance = cand.get("stance")
    title = cand.get("title", "")
    quote = cand.get("quote", "")
    # build content dict from cand fields per type
    content = {}
    for f in ("body", "why_it_matters", "purpose", "steps", "behavior",
              "cadence", "how_to_start", "prompt", "followups"):
        if f in cand and cand[f] is not None:
            content[f] = cand[f]
    from lifekit.cards.types import validate_card, CardValidationError
    try:
        validate_card(ct, title, quote, stance, content)
    except CardValidationError as e:
        return "rejected_invalid", e.errors
    # activity stance rule: activities need author_instructs
    if ct in ("practice", "habit", "reflect") and stance != "author_instructs":
        return "rejected_invalid", ["activities need an author instruction"]
    # anecdote rule: activity with author_states stance already caught above
    return "ok", []
