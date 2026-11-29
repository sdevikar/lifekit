"""Consolidation passes for items."""
from __future__ import annotations

import json
from typing import Any

from lifekit.items.prompts import CONSOLIDATE_SYSTEM, CONSOLIDATE_SCHEMA


def _consolidate_list(provider, model, temperature, lines: list[str]) -> list[dict]:
    """lines: list of "[n] type | title | summary". Returns groups."""
    if not lines:
        return []
    user = "\n".join(lines)
    messages = [{"role": "system", "content": CONSOLIDATE_SYSTEM},
                {"role": "user", "content": user}]
    raw = provider.chat_json_schema(model=model, messages=messages,
                                     json_schema=CONSOLIDATE_SCHEMA, temperature=temperature)
    data = json.loads(raw)
    return data.get("groups", [])


def apply_groups(items: list[dict], groups: list[dict]) -> list[dict]:
    """Apply consolidation group rules; mark merged items. Returns items with status updated."""
    used = set()
    for g in groups:
        keep = g.get("keep")
        merge = g.get("merge", [])
        # validate
        nums = [m for m in merge if isinstance(m, int)]
        if keep not in nums and keep not in [i.get("_n") for i in items]:
            # keep must be a member; if not, use earliest member
            members = [m for m in nums if m is not None]
            if not members:
                continue
            keep = min(members)
        # check all same card type
        types = set()
        for n in [keep] + nums:
            it = _find_item(items, n)
            if it is not None:
                types.add(it.get("card_type"))
        if len(types) > 1:
            continue  # mixed types -> ignore
        # ignore unknown numbers / already used
        valid_nums = []
        for n in nums:
            if n in used:
                continue
            it = _find_item(items, n)
            if it is None:
                continue
            valid_nums.append(n)
        if keep in used:
            continue
        # apply
        kept_item = _find_item(items, keep)
        if kept_item is None:
            continue
        for n in valid_nums:
            if n == keep:
                continue
            it = _find_item(items, n)
            if it is None:
                continue
            it["status"] = "merged"
            it["merged_into"] = kept_item.get("id")
            used.add(n)
        used.add(keep)


def _find_item(items, n):
    for it in items:
        if it.get("_n") == n:
            return it
    return None


def consolidate_chapter(provider, model, temperature, items: list[dict]) -> list[dict]:
    """Per-chapter consolidation. Returns items (mutated)."""
    # build lines
    lines = []
    for idx, it in enumerate(items):
        it["_n"] = idx + 1
        if it.get("status") not in ("kept", None):
            continue
        if it.get("status") == "rejected_ungrounded" or it.get("status", "").startswith("rejected"):
            continue
        lines.append(f"[{it['_n']}] {it['card_type']} | {it['title']} | {str(it.get('summary',''))[:200]}")
    groups = _consolidate_list(provider, model, temperature, lines)
    apply_groups(items, groups)
    return items


def consolidate_book(provider, model, temperature, items: list[dict]) -> list[dict]:
    """Per card type across whole book."""
    by_type = {}
    for it in items:
        if it.get("status") != "kept":
            continue
        by_type.setdefault(it["card_type"], []).append(it)
    for ct, group_items in by_type.items():
        lines = []
        for it in group_items:
            if "_n" not in it:
                it["_n"] = id(it)  # fallback
            lines.append(f"[{it['_n']}] {it['card_type']} | {it['title']} | {str(it.get('summary',''))[:200]}")
        # renumber for this call
        # Use sequential numbers
        renum = {}
        seq_lines = []
        for i, it in enumerate(group_items, start=1):
            renum[it["_n"]] = i
            seq_lines.append(f"[{i}] {it['card_type']} | {it['title']} | {str(it.get('summary',''))[:200]}")
        groups = _consolidate_list(provider, model, temperature, seq_lines)
        # map back
        # apply using sequential numbers by temporarily setting _n
        for it in group_items:
            it["_n_seq"] = renum.get(it["_n"], it["_n"])
        # apply with seq key
        _apply_groups_seq(group_items, groups)
    return items


def _apply_groups_seq(items, groups):
    # reuse apply_groups logic but keyed on _n_seq
    # temporarily swap _n
    for it in items:
        it["_n_orig"] = it.get("_n")
        it["_n"] = it.get("_n_seq", it.get("_n"))
    apply_groups(items, groups)
    for it in items:
        it["_n"] = it.get("_n_orig")
        it.pop("_n_orig", None)
        it.pop("_n_seq", None)
