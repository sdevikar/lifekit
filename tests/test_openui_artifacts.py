"""Generated OpenUI artifacts match their library sources."""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

LIBRARY_FILES = [
    "frontend/src/lib/openui.tsx",
    "frontend/src/lib/openuiShared.tsx",
    "frontend/src/lib/cardLibrary.tsx",
]
CARD_COMPONENTS = {
    "FeedCard", "SourceLabel", "TextContent", "Quote", "Steps", "AuthorAnswer",
}


def source_hash():
    digest = hashlib.sha256()
    for rel in LIBRARY_FILES:
        digest.update(rel.encode())
        digest.update(b"\0")
        digest.update((ROOT / rel).read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def test_prompt_file_matches_library_sources():
    text = (ROOT / "lifekit" / "serve" / "openui_prompt.py").read_text()
    match = re.search(r"^# @openui-source-hash: ([0-9a-f]{64})$", text, re.M)
    assert match, "openui_prompt.py has no source-hash header"
    assert match.group(1) == source_hash()


def test_card_schema_matches_library_sources():
    data = json.loads((ROOT / "lifekit" / "cards" / "openui_card_schema.json").read_text())
    assert data["source_hash"] == source_hash()
    assert data["root"] == "FeedCard"
    assert set(data["schema"]["properties"]) == CARD_COMPONENTS
