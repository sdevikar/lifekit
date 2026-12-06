"""Items stage for ingest."""
from __future__ import annotations

import json
import sqlite3
import time
import uuid
from pathlib import Path

from lifekit.cards.types import card_type_for
from lifekit.items.anchor import find_anchor, anchored
from lifekit.items.config import load_items_config
from lifekit.items.consolidate import consolidate_chapter, consolidate_book
from lifekit.items.extract import build_windows, extract_window, validate_candidate
from lifekit.items.judge import judge_items
from lifekit.items.prompts import prompt_hash
from lifekit.llm import get_provider, resolve_config


_STATUS_LABELS = {
    "kept": "kept",
    "merged": "merged",
    "rejected_not_useful": "not useful",
    "rejected_ungrounded": "ungrounded",
    "rejected_invalid": "invalid",
}


def summary_line(stats):
    status = stats["status"]
    parts = [f"{label} {status[key]}" for key, label in _STATUS_LABELS.items() if status.get(key)]
    types = " · ".join(f"{ct} {n}" for ct, n in sorted(stats["card_type"].items()))
    return f"items: {' · '.join(parts)} | {types} | model calls {stats['model_calls']}"


def run_items_stage(db_path, book_id, run_id=None, provider=None, model=None):
    cfg = load_items_config()
    if provider is None:
        pcfg = resolve_config()
        provider = get_provider(pcfg)
        model = model or pcfg.model
    temperature = cfg["extract_temperature"]
    judge_temp = cfg["judge_temperature"]
    pace = cfg["pace_seconds"]

    from lifekit.db.schema import init_db
    init_db(db_path)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        # gather body top-level sections
        sections = conn.execute(
            "SELECT idx, title FROM sections WHERE book_id=? AND kind='body' AND parent_idx IS NULL ORDER BY idx",
            (book_id,),
        ).fetchall()
        # passages by section
        all_items = []
        position_counter = 0
        run_rec = None
        from lifekit.runs import record_run
        if run_id is None:
            run_id = record_run(db_path, book_id, "items", status="running",
                                model=model, prompt_hash=prompt_hash())
        # process each top-level body section
        for sec in sections:
            sec_idx = sec["idx"]
            # gather passages: this section + descendants
            desc_idxs = [r[0] for r in conn.execute(
                "SELECT idx FROM sections WHERE book_id=? AND (idx=? OR parent_idx=?)",
                (book_id, sec_idx, sec_idx),
            ).fetchall()]
            # also deeper descendants: simple - include sections whose ancestor is sec_idx
            # gather all sections whose top ancestor is sec_idx
            all_secs = conn.execute(
                "SELECT idx, parent_idx FROM sections WHERE book_id=?", (book_id,)).fetchall()
            in_section = set([sec_idx])
            changed = True
            while changed:
                changed = False
                for r in all_secs:
                    if r["parent_idx"] in in_section and r["idx"] not in in_section:
                        in_section.add(r["idx"]); changed = True
            passage_rows = conn.execute(
                "SELECT id, section_idx, n, text FROM passages WHERE book_id=? AND section_idx IN (%s) ORDER BY section_idx, n"
                % ",".join("?" * len(in_section)),
                (book_id, *in_section),
            ).fetchall()
            passages = [(r["id"], r["text"]) for r in passage_rows]
            # section title map for window context
            sec_title = sec["title"]
            windows = build_windows(passages, cfg["window_chars"], cfg["overlap_passages"])
            section_items = []
            for w in windows:
                time.sleep(0)
                cands = extract_window(provider, model, temperature, "", sec_title, w)
                # map window passages for anchoring
                for c in cands:
                    # validate
                    status, errs = validate_candidate(c)
                    quote = c.get("quote", "")
                    anchor_pid = None
                    if status == "ok":
                        if anchored(quote, " ".join(t for _, t in w)):
                            anchor_pid = find_anchor(quote, w)
                        else:
                            status = "rejected_ungrounded"
                            errs = ["quote not found"]
                    card_type = card_type_for(c.get("kind")) if status == "ok" else (card_type_for(c.get("kind")) or "insight")
                    # build content
                    content = {}
                    for f in ("body", "why_it_matters", "purpose", "steps", "behavior",
                              "cadence", "how_to_start", "prompt", "followups", "summary"):
                        if f in c and c[f] is not None:
                            content[f] = c[f]
                    # summary goes into content? keep summary separately not in schema; store in content
                    item = {
                        "book_id": book_id,
                        "run_id": run_id,
                        "section_idx": sec_idx,
                        "passage_id": anchor_pid,
                        "position": 0,
                        "kind": c.get("kind"),
                        "card_type": card_type,
                        "stance": c.get("stance"),
                        "title": c.get("title"),
                        "quote": quote,
                        "content": json.dumps(content),
                        "status": status if status != "ok" else "kept",
                        "reason": "; ".join(errs) if errs else None,
                        "useful_rating": None,
                        "fail_codes": None,
                        "item_key": None,
                        "summary": c.get("summary"),
                    }
                    # item_key
                    import hashlib
                    norm_q = " ".join(quote.split()).lower()
                    item["item_key"] = hashlib.sha1(f"{book_id}|{card_type}|{norm_q}".encode()).hexdigest()
                    if pace:
                        time.sleep(0)
                    section_items.append(item)
            # per-chapter consolidation
            consolidate_chapter(provider, model, cfg["extract_temperature"], section_items)
            # position assignment
            for it in section_items:
                position_counter += 1
                it["position"] = sec_idx * 1_000_000 + position_counter * 1000
            all_items.extend(section_items)
        # deterministic exact-key guard: first kept item wins, later copies merge
        seen_keys = set()
        for it in all_items:
            if it["status"] != "kept":
                continue
            if it["item_key"] in seen_keys:
                it["status"] = "merged"
                it["merged_into_key"] = it["item_key"]
            else:
                seen_keys.add(it["item_key"])
        # book-level consolidation per card type
        consolidate_book(provider, model, cfg["extract_temperature"], all_items)
        # judge
        # attach section title for judge context
        sec_title_map = {s["idx"]: s["title"] for s in sections}
        for it in all_items:
            it["section_title"] = sec_title_map.get(it["section_idx"], "")
        judge_items(provider, model, judge_temp, all_items, pace_seconds=pace)
        # replace items for book in one transaction
        conn.execute("DELETE FROM items WHERE book_id=?", (book_id,))
        for it in all_items:
            conn.execute(
                """INSERT INTO items (book_id, run_id, section_idx, passage_id, position, kind, card_type, stance, title, quote, content, status, merged_into, reason, useful_rating, fail_codes, item_key)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (it["book_id"], it["run_id"], it["section_idx"], it["passage_id"], it["position"],
                 it["kind"], it["card_type"], it["stance"], it["title"], it["quote"], it["content"],
                 it["status"], None, it.get("reason"),
                 it.get("useful_rating"), json.dumps(it.get("fail_codes")) if it.get("fail_codes") is not None else None,
                 it["item_key"]),
            )
        # rows have ids only now; link merged items to the kept row they point at
        linked = set()
        for it in all_items:
            target = it.get("merged_into_key") if it["status"] == "merged" else None
            if not target or it["item_key"] in linked:
                continue
            linked.add(it["item_key"])
            conn.execute(
                """UPDATE items SET merged_into = (
                     SELECT id FROM items
                     WHERE book_id = ? AND run_id = ? AND item_key = ? AND status = 'kept'
                     ORDER BY id LIMIT 1)
                   WHERE book_id = ? AND run_id = ? AND item_key = ? AND status = 'merged'""",
                (book_id, run_id, target, book_id, run_id, it["item_key"]),
            )
        conn.commit()
        # stats
        from collections import Counter
        status_counts = Counter(it["status"] for it in all_items)
        type_counts = Counter(it["card_type"] for it in all_items)
        stats = {"status": dict(status_counts), "card_type": dict(type_counts),
                 "model_calls": len(sections)}
        conn.close()
        c = sqlite3.connect(str(db_path))
        c.execute("UPDATE runs SET status=?, counts=?, finished_at=CURRENT_TIMESTAMP WHERE id=?",
                  ("ok", json.dumps(stats), run_id))
        c.commit()
        c.close()
        print(summary_line(stats))
        return run_id
    except Exception as e:
        conn.rollback()
        conn.close()
        c = sqlite3.connect(str(db_path))
        c.execute("UPDATE runs SET status=?, counts=?, finished_at=CURRENT_TIMESTAMP WHERE id=?",
                  ("failed", json.dumps({"error": str(e)}), run_id))
        c.commit()
        c.close()
        raise
