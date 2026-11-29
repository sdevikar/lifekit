"""Anchor a quote to a passage; reject if not present."""
from __future__ import annotations

from lifekit.validate.validator import normalize_ws


def find_anchor(quote: str, window_passages: list[tuple[str, str]]) -> str | None:
    """Return passage id where normalized quote starts, or None.

    window_passages: list of (passage_id, text) in reading order.
    Builds normalized window text and a char->passage map.
    """
    # Build normalized char list with passage id per char (approximate).
    # Simpler: normalize each passage and search passage by passage with overlap.
    nq = normalize_ws(quote)
    if not nq:
        return None
    # Build full normalized text and map positions to passage ids.
    parts = []
    pos_to_passage = []
    for pid, text in window_passages:
        nt = normalize_ws(text)
        # track start index in concatenated normalized (with space separators)
        start = len(parts)
        # we append nt + " "
        chunk_chars = list(nt)
        parts.append(nt)
        # map each char position in this chunk to pid; plus trailing space
        pos_to_passage.extend([pid] * len(nt))
        pos_to_passage.append(pid)  # space separator belongs to this passage
    full = " ".join(parts)
    # Now find nq in full
    idx = full.find(nq)
    if idx == -1:
        return None
    # map idx to passage
    # pos_to_passage length may differ from full length due to join spacing;
    # rebuild a robust map by walking.
    # Recompute mapping aligned to full string.
    mapping = []
    offset = 0
    for pid, text in window_passages:
        nt = normalize_ws(text)
        # segment in full: nt then (space if not last)
        seg = nt
        mapping.extend([pid] * len(seg))
        if offset + len(seg) < len(full):
            mapping.append(pid)  # space
        offset += len(seg) + 1
    if idx >= len(mapping):
        return window_passages[0][0] if window_passages else None
    return mapping[idx]


def anchored(quote: str, text: str) -> bool:
    q = normalize_ws(quote)
    t = normalize_ws(text)
    return bool(q) and q in t
