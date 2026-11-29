"""Usefulness golden-set labelling and report."""
from __future__ import annotations

import json
import random
import sqlite3
import time
from pathlib import Path

from lifekit.items.config import load_items_config


def _items_for_book(db_path, book_id):
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT id, item_key, card_type, title, quote, content, status, useful_rating, reason, section_idx FROM items WHERE book_id=?",
        (book_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def sample_items(db_path, book_id, n=60, seed=42):
    cfg = load_items_config()
    n = n or cfg["label_sample"]
    items = [it for it in _items_for_book(db_path, book_id)
             if it["status"] in ("kept", "rejected_not_useful")]
    # group by card type
    by_type = {}
    for it in items:
        by_type.setdefault(it["card_type"], []).append(it)
    types = list(by_type.keys())
    if not types:
        return []
    per = -(-n // len(types))  # ceil
    rng = random.Random(seed)
    chosen = []
    chosen_keys = set()
    for t in types:
        pool = list(by_type[t])
        rng.shuffle(pool)
        take = min(per, len(pool))
        for it in pool[:take]:
            if it["item_key"] not in chosen_keys:
                chosen.append(it)
                chosen_keys.add(it["item_key"])
    # fill remainder from largest groups
    if len(chosen) < n:
        remaining = [it for it in items if it["item_key"] not in chosen_keys]
        rng.shuffle(remaining)
        for it in remaining:
            if len(chosen) >= n:
                break
            chosen.append(it)
            chosen_keys.add(it["item_key"])
    return chosen[:n]


def _label_path(book_id):
    return Path("evals") / "usefulness" / book_id / "labels.jsonl"


def load_labels(book_id):
    p = _label_path(book_id)
    labels = {}
    if p.exists():
        for line in p.read_text().splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                d = json.loads(line)
                labels[d["key"]] = d
            except Exception:
                pass
    return labels


def label_items(db_path, book_id, n=60, input_fn=None, output_fn=None):
    if input_fn is None:
        input_fn = input
    if output_fn is None:
        output_fn = print
    cfg = load_items_config()
    n = n or cfg["label_sample"]
    items = sample_items(db_path, book_id, n=n)
    labels = load_labels(book_id)
    p = _label_path(book_id)
    p.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    for it in items:
        if it["item_key"] in labels:
            continue
        content = it["content"]
        try:
            content = json.loads(content)
        except Exception:
            pass
        summary = content.get("summary") if isinstance(content, dict) else ""
        output_fn(f"[{it['card_type']}] {it['title']}")
        output_fn(f"  {summary}")
        output_fn(f"  quote: {it['quote']}")
        output_fn(f"  section_idx: {it['section_idx']}")
        # hide status/rating/reason
        try:
            ans = input_fn().strip().lower()
        except EOFError:
            ans = "q"
        if ans == "q":
            break
        if ans == "s":
            continue
        if ans in ("y", "n"):
            label = "y" if ans == "y" else "n"
            rec = {"key": it["item_key"], "card_type": it["card_type"],
                   "title": it["title"], "label": label, "at": time.time()}
            with p.open("a") as f:
                f.write(json.dumps(rec) + "\n")
            labels[it["item_key"]] = rec
            count += 1
    return count


def report(db_path, book_id):
    cfg = load_items_config()
    threshold = cfg["precision_target"]
    min_labels = cfg["min_labels"]
    items = _items_for_book(db_path, book_id)
    item_by_key = {it["item_key"]: it for it in items}
    labels = load_labels(book_id)
    # match labels to current items
    matched = []
    for key, lab in labels.items():
        if key in item_by_key:
            matched.append((lab, item_by_key[key]))
    # precision: judge-kept labelled items that user marked useful
    judge_kept = [m for m in matched if m[1]["status"] == "kept"]
    user_useful = [m for m in matched if m[0]["label"] == "y"]
    tp = sum(1 for lab, it in matched if lab["label"] == "y" and it["status"] == "kept")
    precision = (tp / len(judge_kept)) if judge_kept else 0.0
    recall = (tp / len(user_useful)) if user_useful else 0.0
    # per card type
    per_type = {}
    for ct in set(it["card_type"] for it in items):
        jk = [m for m in matched if m[1]["card_type"] == ct and m[1]["status"] == "kept"]
        uu = [m for m in matched if m[1]["card_type"] == ct and m[0]["label"] == "y"]
        tpt = sum(1 for lab, it in matched if it["card_type"] == ct and lab["label"] == "y" and it["status"] == "kept")
        per_type[ct] = {
            "precision": (tpt / len(jk)) if jk else 0.0,
            "recall": (tpt / len(uu)) if uu else 0.0,
            "n": len(jk),
        }
    # status counts
    from collections import Counter
    status_counts = Counter(it["status"] for it in items)
    section_counts = Counter(str(it["section_idx"]) for it in items)
    # run id / model / prompt hash from runs
    conn = sqlite3.connect(str(db_path))
    run_row = conn.execute(
        "SELECT id, model, prompt_hash FROM runs WHERE book_id=? AND stage='items' ORDER BY id DESC LIMIT 1",
        (book_id,),
    ).fetchone()
    conn.close()
    run_id = run_row[0] if run_row else None
    model = run_row[1] if run_row else None
    ph = run_row[2] if run_row else None

    lines = []
    lines.append(f"# Usefulness report — {book_id}")
    lines.append("")
    lines.append(f"- run id: {run_id}")
    lines.append(f"- model: {model}")
    lines.append(f"- prompt hash: {ph}")
    lines.append(f"- labels used: {len(matched)}")
    lines.append("")
    lines.append(f"Precision: {precision:.2f} ({len(judge_kept)} items)")
    lines.append(f"Recall: {recall:.2f}")
    lines.append("")
    lines.append("## Per card type")
    for ct, d in per_type.items():
        lines.append(f"- {ct}: precision {d['precision']:.2f}, recall {d['recall']:.2f}, n={d['n']}")
    lines.append("")
    lines.append("## Item counts per status")
    for st, c in status_counts.items():
        lines.append(f"- {st}: {c}")
    lines.append("")
    lines.append("## Item counts per section")
    for sec, c in section_counts.items():
        lines.append(f"- section {sec}: {c}")
    lines.append("")
    # gate
    gate = "PASS" if (precision >= threshold and len(matched) >= min_labels) else "FAIL"
    if len(matched) < min_labels:
        lines.append(f"Warning: fewer than {min_labels} labels — not a reliable gate")
    lines.append(f"Gate: {gate}")
    report_text = "\n".join(lines) + "\n"
    out_path = _label_path(book_id).parent / "report.md"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(report_text)
    return {"precision": precision, "recall": recall, "gate": gate,
            "labels": len(matched), "report_path": str(out_path)}
