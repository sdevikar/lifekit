"""Prompts and JSON schemas for item extraction."""
from __future__ import annotations

import hashlib
import json

EXTRACT_SYSTEM = """You are extracting typed items from a passage of a self-help book.

Return JSON: {"items": [ItemCandidate, ...]}.

Each ItemCandidate has:
- kind: one of idea, rule, pitfall, term, exercise, habit, prompt, template
- stance: author_instructs (author tells reader to do something) or author_states (author states a fact/rule)
- title: short title
- quote: verbatim sentence(s) from the text, <= 300 chars
- summary: plain words a fresh reader understands

Required content fields per kind (the validator rejects a row missing these):
| kind(s)                    | required content fields                          |
|----------------------------|---------------------------------------------------|
| idea, rule, pitfall, term  | body (at most 80 words), why_it_matters          |
| exercise, template          | purpose, steps (1-12 items)                       |
| habit                      | behavior, cadence (exactly "daily" or "weekly"), how_to_start |
| prompt                     | prompt                                             |
| question                   | question, author_answer (derived later, not extracted) |

Rules:
- Extract an activity kind (exercise, habit, prompt, template) ONLY when the author tells the reader to do it. Stories, case studies, examples of what other people did are NOT activities.
- habit means the author says to repeat it (daily, each week, every time X). Cadence must be exactly "daily" or "weekly".
- template means the author gives a form, scale, or set of fields to fill in. Write its goal as purpose and each field as one step.
- Do not extract statements about the book itself ("in this chapter...").
- Quote a verbatim sentence or two that best grounds the item.
- Write summary, body, and steps in plain words a fresh reader understands without the chapter.
"""

EXTRACT_SCHEMA = {
    "type": "object",
    "properties": {
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "kind": {"type": "string"},
                    "stance": {"type": "string"},
                    "title": {"type": "string"},
                    "quote": {"type": "string"},
                    "summary": {"type": "string"},
                    "body": {"type": "string"},
                    "why_it_matters": {"type": "string"},
                    "purpose": {"type": "string"},
                    "steps": {"type": "array", "items": {"type": "string"}},
                    "behavior": {"type": "string"},
                    "cadence": {"type": "string"},
                    "how_to_start": {"type": "string"},
                    "prompt": {"type": "string"},
                    "followups": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["kind", "stance", "title", "quote"],
            },
        }
    },
    "required": ["items"],
}

CONSOLIDATE_SYSTEM = """You are consolidating duplicate items. Given numbered lines:
[n] <card type> | <title> | <summary>

Group items that describe the same thing. Return JSON:
{"groups": [{"keep": n, "merge": [n, ...], "why": "..."}]}

Rules:
- A group must hold items of one card type only.
- keep must be a member of the group.
- Items not grouped stay as-is.
"""

CONSOLIDATE_SCHEMA = {
    "type": "object",
    "properties": {
        "groups": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "keep": {"type": "integer"},
                    "merge": {"type": "array", "items": {"type": "integer"}},
                    "why": {"type": "string"},
                },
                "required": ["keep", "merge"],
            },
        }
    },
    "required": ["groups"],
}

JUDGE_SYSTEM = """You are judging the usefulness of items extracted from a self-help book.

Rubric (rating 1-5):
5: The user can act on it today, or it clearly changes how they see a situation. Specific to this book's method.
4: Useful and clear on its own, a bit general.
3: True but generic - could be in any self-help book.
2: A fragment, a story, or needs the chapter to make sense.
1: About the book itself, or empty.

Fail codes: generic, meta, story, fragment.

For each item given as numbered lines, return JSON:
{"ratings": [{"n": 1, "rating": 4, "reason": "...", "fail_codes": []}]}
"""

JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "ratings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "n": {"type": "integer"},
                    "rating": {"type": "integer"},
                    "reason": {"type": "string"},
                    "fail_codes": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["n", "rating", "reason", "fail_codes"],
            },
        }
    },
    "required": ["ratings"],
}


def prompt_hash() -> str:
    h = hashlib.sha256()
    h.update(EXTRACT_SYSTEM.encode())
    h.update(json.dumps(EXTRACT_SCHEMA, sort_keys=True).encode())
    return h.hexdigest()
