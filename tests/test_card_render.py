"""Card layouts render to OpenUI Lang that the real parser accepts."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from lifekit.cards.render import lit, render_card

LABEL = "Designing Your Life"
LOCATOR = "Chapter 2 · Building a Compass"

SAMPLES = {
    "insight": {
        "title": "Make a good choice",
        "quote": "Pick the choice that makes the best story.",
        "content": {
            "body": "A good choice is one you can tell a good story about.",
            "why_it_matters": "It lowers the cost of a wrong choice.",
        },
    },
    "practice": {
        "title": "Write your Workview",
        "quote": "Write a short reflection on your view of work.",
        "content": {
            "purpose": "Know what work means to you.",
            "steps": ["Set a 30-minute timer.", "Write about 250 words.",
                      "Read it aloud.", "Name one change."],
        },
    },
    "habit": {
        "title": "Morning check-in",
        "quote": "Ask yourself each morning what matters.",
        "content": {
            "behavior": "Name the one thing that matters today.",
            "cadence": "daily",
            "how_to_start": "Keep a note by the bed.",
        },
    },
    "reflect": {
        "title": "Where are you now?",
        "quote": "Start where you are.",
        "content": {
            "prompt": "Describe your current situation.",
            "followups": ["What feels stuck?", "What feels open?"],
        },
    },
    "question": {
        "title": "Building a compass",
        "quote": "A compass points, it does not decide.",
        "content": {
            "question": "What does a compass do that a map does not?",
            "author_answer": "It keeps you oriented while you choose a direction.",
        },
    },
    "escapes": {
        "title": 'He said "go"',
        "quote": 'A backslash \\ and a "quote" — and an em dash.',
        "content": {
            "body": 'Line one\nLine two with a "quote", a \\ backslash, — and café.',
            "why_it_matters": "Escaping must survive.",
        },
    },
}


def _programs():
    out = []
    for key, sample in SAMPLES.items():
        card = {
            "type": "insight" if key == "escapes" else key,
            "title": sample["title"],
            "quote": sample["quote"],
            "content": sample["content"],
        }
        out.append(render_card(card, LABEL, LOCATOR))
    return out


def test_steps_match_content():
    program = render_card(
        {"type": "practice", "title": "T", "quote": "Q",
         "content": {"purpose": "P", "steps": ["One", "Two", "Three", "Four"]}},
        LABEL, LOCATOR,
    )
    assert 'Steps(["One", "Two", "Three", "Four"])' in program


def test_lit_roundtrips_escapes():
    text = 'Line one\nLine two "quoted" \\ backslash — café'
    assert json.loads(lit(text)) == text


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_every_layout_parses():
    requests = [{"id": str(i), "program": p} for i, p in enumerate(_programs())]
    proc = subprocess.run(
        ["node", str(ROOT / "frontend" / "scripts" / "validate_openui.mjs")],
        input="\n".join(json.dumps(r) for r in requests) + "\n",
        text=True,
        capture_output=True,
        cwd=ROOT,
    )
    assert proc.returncode == 0, proc.stderr
    replies = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
    assert len(replies) == len(requests)
    for reply in replies:
        assert reply["errors"] == [], reply
