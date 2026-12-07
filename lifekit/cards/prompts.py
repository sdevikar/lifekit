"""Prompt, schema, and hash for derived question cards (design D5)."""
from __future__ import annotations

import hashlib
import json

from lifekit.cards.types import QuestionContent

QUESTION_SYSTEM = """You write one self-check question and the author's answer
about an item from a self-help book.

Return JSON: {"question": "...", "author_answer": "..."}.

Rules:
- Ask one question that a reader who understood the item can answer in a few
  sentences.
- author_answer restates the item's body or rule in at most 60 words.
- Use only the item's text and quote. Do not add outside facts.
"""

QUESTION_SCHEMA = QuestionContent.model_json_schema()


def question_messages(source) -> list[dict[str, str]]:
    content = json.loads(source["content"] or "{}")
    user = (
        f"Title: {source['title']}\n"
        f"Quote: {source['quote']}\n"
        f"Content:\n{json.dumps(content, ensure_ascii=False, indent=2)}"
    )
    return [
        {"role": "system", "content": QUESTION_SYSTEM},
        {"role": "user", "content": user},
    ]


def prompt_hash() -> str:
    digest = hashlib.sha256()
    digest.update(QUESTION_SYSTEM.encode())
    digest.update(json.dumps(QUESTION_SCHEMA, sort_keys=True).encode())
    return digest.hexdigest()
