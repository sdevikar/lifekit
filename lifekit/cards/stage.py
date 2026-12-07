"""Cards stage: kept items become stored cards, plus question cards per chapter."""
from __future__ import annotations

import json
import sqlite3
from collections import Counter

from lifekit.cards.generate import (
    assign_positions,
    card_id,
    content_hash,
    item_cards,
    make_question_card,
    question_sources,
)
from lifekit.cards.prompts import QUESTION_SCHEMA, prompt_hash, question_messages
from lifekit.cards.render import render_card
from lifekit.cards.types import CardValidationError, validate_card
from lifekit.llm import get_provider, resolve_config
from lifekit.runs import record_run


def summary_line(stats: dict) -> str:
    types = " · ".join(f"{name} {n}" for name, n in sorted(stats["type"].items()))
    line = f"cards {stats['cards']}"
    if types:
        line += f" ({types})"
    line += f" · retired {stats['retired']}"
    if stats.get("collided"):
        line += f" · collided {stats['collided']}"
    line += (
        f" · questions {stats['questions']} "
        f"(reused {stats['reused']}, failed {stats['failed']})"
        f" · model calls {stats['model_calls']}"
    )
    return line


def _generate_question(provider, model, source):
    """Return (content, attempts, errors); content is None after three failures."""
    messages = question_messages(source)
    errors: list[str] = []
    attempts = 0
    for attempt in range(3):
        attempts += 1
        raw = ""
        try:
            raw = provider.chat_json_schema(
                model=model, messages=messages,
                json_schema=QUESTION_SCHEMA,
                temperature=0.2,
            )
            data = json.loads(raw)
            validate_card("question", source["title"], source["quote"], "inferred", data)
            return data, attempts, []
        except CardValidationError as e:
            errors = e.errors
        except json.JSONDecodeError:
            errors = ["invalid JSON"]
        except Exception as e:  # provider failure is retried like invalid content
            errors = [str(e)]
        if attempt < 2:
            messages = messages + [
                {"role": "assistant", "content": raw},
                {"role": "user", "content": (
                    "Your answer failed validation: " + "; ".join(errors)
                    + ". Return corrected JSON."
                )},
            ]
    return None, attempts, errors


def run_cards_stage(db_path, book_id, run_id=None, provider=None, model=None, force=False):
    if provider is None:
        pcfg = resolve_config()
        provider = get_provider(pcfg)
        model = model or pcfg.model

    from lifekit.db.schema import init_db

    init_db(db_path)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        book = conn.execute("SELECT title FROM books WHERE id=?", (book_id,)).fetchone()
        if book is None:
            raise ValueError(f"book not found: {book_id}")
        book_title = book["title"]
        section_titles = {
            r["idx"]: r["title"]
            for r in conn.execute(
                "SELECT idx, title FROM sections WHERE book_id=?", (book_id,)
            )
        }
        rows = [
            dict(r) for r in conn.execute(
                "SELECT * FROM items WHERE book_id=? AND status='kept' ORDER BY position",
                (book_id,),
            )
        ]
        prompt_hash_value = prompt_hash()
        if run_id is None:
            run_id = record_run(
                db_path, book_id, "cards", status="running",
                model=model, prompt_hash=prompt_hash_value,
            )

        cards, collided = item_cards(rows, book_title, section_titles)
        stats = {
            "collided": collided, "questions": 0, "reused": 0, "failed": 0,
            "model_calls": 0, "question_failures": [],
        }

        for source in question_sources(rows):
            source_content = json.loads(source["content"] or "{}")
            source_hash = content_hash(source_content, source["title"], source["quote"])
            cid = card_id(book_id, "question", source["quote"])
            stored = conn.execute(
                "SELECT content, content_hash, prompt_hash FROM cards WHERE id=?",
                (cid,),
            ).fetchone()
            if (
                stored is not None and not force
                and stored["content_hash"] == source_hash
                and stored["prompt_hash"] == prompt_hash_value
            ):
                content = json.loads(stored["content"])
                stats["reused"] += 1
            else:
                content, calls, errors = _generate_question(provider, model, source)
                stats["model_calls"] += calls
                if content is None:
                    stats["failed"] += 1
                    stats["question_failures"].append(
                        {"item_key": source["item_key"], "errors": errors}
                    )
                    continue
            card = make_question_card(source, content, section_titles)
            card["prompt_hash"] = prompt_hash_value
            cards.append(card)
            stats["questions"] += 1

        ordered = assign_positions(cards)
        for card in ordered:
            card["card_ui"] = render_card(card, card["label"], card["locator"])

        active = {
            r[0] for r in conn.execute(
                "SELECT id FROM cards WHERE book_id=? AND retired_at IS NULL",
                (book_id,),
            )
        }
        produced = {c["id"] for c in ordered}
        stats["retired"] = len(active - produced)
        stats["cards"] = len(ordered)
        stats["type"] = dict(Counter(c["type"] for c in ordered))

        for card in ordered:
            conn.execute(
                """INSERT INTO cards
                   (id, book_id, item_key, type, stance, title, quote, passage_id,
                    section_idx, position, content, card_ui, content_hash,
                    prompt_hash, run_id, retired_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,NULL)
                   ON CONFLICT(id) DO UPDATE SET
                     item_key=excluded.item_key,
                     type=excluded.type,
                     stance=excluded.stance,
                     title=excluded.title,
                     quote=excluded.quote,
                     passage_id=excluded.passage_id,
                     section_idx=excluded.section_idx,
                     position=excluded.position,
                     content=excluded.content,
                     card_ui=excluded.card_ui,
                     content_hash=excluded.content_hash,
                     prompt_hash=excluded.prompt_hash,
                     run_id=excluded.run_id,
                     retired_at=NULL,
                     updated_at=CURRENT_TIMESTAMP""",
                (
                    card["id"], card["book_id"], card["item_key"], card["type"],
                    card["stance"], card["title"], card["quote"], card["passage_id"],
                    card["section_idx"], card["position"],
                    json.dumps(card["content"], ensure_ascii=False),
                    card["card_ui"], card["content_hash"], card["prompt_hash"], run_id,
                ),
            )
        if produced:
            placeholders = ",".join("?" * len(produced))
            conn.execute(
                f"""UPDATE cards SET retired_at=CURRENT_TIMESTAMP,
                    updated_at=CURRENT_TIMESTAMP
                    WHERE book_id=? AND retired_at IS NULL
                    AND id NOT IN ({placeholders})""",
                (book_id, *produced),
            )
        else:
            conn.execute(
                """UPDATE cards SET retired_at=CURRENT_TIMESTAMP,
                   updated_at=CURRENT_TIMESTAMP
                   WHERE book_id=? AND retired_at IS NULL""",
                (book_id,),
            )
        conn.commit()
        conn.close()

        finish = sqlite3.connect(str(db_path))
        finish.execute(
            "UPDATE runs SET status=?, counts=?, finished_at=CURRENT_TIMESTAMP WHERE id=?",
            ("ok", json.dumps(stats), run_id),
        )
        finish.commit()
        finish.close()
        print(summary_line(stats))
        return run_id
    except Exception as e:
        conn.rollback()
        conn.close()
        finish = sqlite3.connect(str(db_path))
        finish.execute(
            "UPDATE runs SET status=?, counts=?, finished_at=CURRENT_TIMESTAMP WHERE id=?",
            ("failed", json.dumps({"error": str(e)}), run_id),
        )
        finish.commit()
        finish.close()
        raise
