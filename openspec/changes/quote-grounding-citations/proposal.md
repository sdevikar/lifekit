# Proposal — quote-grounding-citations

## Why

Grounding is honest but blunt. `find_anchor` searches only the current window,
so a quote that spans more than one passage across a window boundary is
rejected as `rejected_ungrounded` even though it exists in the book. One `dyl`
run has 278 ungrounded rows; some share this cause. The function also stores
only the first passage, has no offset or end position, and its char-to-passage
map is approximate around separators. `passages.char_start`/`char_end` are
written as NULL by the structure stage.

The result is enough for a "From the book" label but not enough to show where
a quote came from, and valid quotes can be discarded before the judge sees
them.

## What Changes

- Check a quote against the item's whole section (all its passages), not only
  the window. The window still controls what the model reads; the section
  controls what counts as grounded.
- Store the citation span for a grounded quote: start passage, end passage, and
  start/end offsets into the section's normalized text.
- Add `items.quote_end_passage_id`, `items.quote_char_start`, and
  `items.quote_char_end` with additive `ALTER TABLE ADD COLUMN` in `init_db`.
  Existing rows keep their current values; the new columns are NULL.
- Tests for a quote spanning a window boundary, a quote spanning three
  passages, an invented quote, and offsets that round-trip to the section text.
- No re-extraction. Old items stay valid with the start passage they already
  have.

## Capabilities

### New Capabilities

- `quote-grounding`: how a quote is verified against the book and what citation
  data is stored for it.

### Modified Capabilities

None at the main-spec level. The in-flight `item-extraction-v2` change owns the
item pipeline; this change adds the citation behavior.

## Impact

- `lifekit/items/anchor.py` (span search and offsets)
- `lifekit/items/stage.py` (ground against the section, store the span)
- `lifekit/db/schema.py` (three additive columns)
- `tests/test_items.py`
- Existing databases are altered in place; no table rebuild or re-extraction.
