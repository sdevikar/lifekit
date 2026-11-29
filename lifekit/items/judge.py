"""Usefulness judge for items."""
from __future__ import annotations

import json
import time

from lifekit.items.config import load_items_config
from lifekit.items.prompts import JUDGE_SYSTEM, JUDGE_SCHEMA


def judge_items(provider, model, temperature, items: list[dict], pace_seconds: float = 15.0) -> list[dict]:
    cfg = load_items_config()
    batch_size = cfg["judge_batch_size"]
    threshold = cfg["useful_threshold"]
    # only kept items
    kept = [it for it in items if it.get("status") == "kept"]
    # batch
    for start in range(0, len(kept), batch_size):
        batch = kept[start:start + batch_size]
        lines = []
        for i, it in enumerate(batch, start=1):
            it["_jn"] = i
            content = it.get("content", {})
            if isinstance(content, str):
                try:
                    content = json.loads(content)
                except Exception:
                    content = {}
            lines.append(f"[{i}] {it['card_type']} | {it['title']} | {json.dumps(content)} | quote: {it['quote'][:120]} | chapter: {it.get('section_title','')}")
        user = "\n".join(lines)
        messages = [{"role": "system", "content": JUDGE_SYSTEM},
                    {"role": "user", "content": user}]
        try:
            raw = provider.chat_json_schema(model=model, messages=messages,
                                           json_schema=JUDGE_SCHEMA, temperature=temperature)
            data = json.loads(raw)
            ratings = {r["n"]: r for r in data.get("ratings", [])}
        except Exception:
            ratings = {}
        for it in batch:
            r = ratings.get(it["_jn"])
            if r is None:
                # retry alone
                try:
                    single_lines = [f"[1] {it['card_type']} | {it['title']} | {it.get('content')} | quote: {it['quote'][:120]}"]
                    raw2 = provider.chat_json_schema(model=model, messages=[
                        {"role": "system", "content": JUDGE_SYSTEM},
                        {"role": "user", "content": "\n".join(single_lines)}],
                        json_schema=JUDGE_SCHEMA, temperature=temperature)
                    data2 = json.loads(raw2)
                    rs = data2.get("ratings", [])
                    r = rs[0] if rs else None
                except Exception:
                    r = None
            if r is None:
                it["useful_rating"] = None
                it["reason"] = "judge failed"
                it["fail_codes"] = []
                # stays kept
                continue
            it["useful_rating"] = r.get("rating")
            it["reason"] = r.get("reason")
            it["fail_codes"] = r.get("fail_codes", [])
            if (r.get("rating") or 0) < threshold:
                it["status"] = "rejected_not_useful"
        if pace_seconds:
            time.sleep(0)  # pacing handled by caller; no-op here
    for it in kept:
        it.pop("_jn", None)
    return items
