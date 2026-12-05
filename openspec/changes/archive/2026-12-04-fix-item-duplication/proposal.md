# Proposal — fix-item-duplication

## Why

The items stage stores each candidate many times. A fresh `dyl` run has 3,852
rows but only 614 distinct `item_key`s. Among `kept` rows, 547 rows are just
120 distinct keys; one insight appears 13 times and one practice 12 times.

Root cause: in `lifekit/items/stage.py`, `all_items.extend(section_items)` sits
inside the `for w in windows` loop. Every window re-adds all items from the
previous windows, and the same dict object is inserted once per repetition.
This violates two existing `item-extraction` requirements: duplicate
consolidation and "a new items run replaces the book's earlier items". A second
defect hides the links: `merged_into` is NULL on all 399 merged rows because it
is read from `kept_item["id"]` before any row exists.

Without the fix, slice 4 would generate duplicate cards, run counts and the eval
sample would be wrong, and the existing data cannot be trusted for the
usefulness gate.

## What Changes

- Move the accumulation out of the window loop so each candidate enters
  `all_items` once, after chapter consolidation and position assignment.
- Add a deterministic guard before book consolidation: group candidates by
  `item_key` (book, card type, normalized quote); the first stays `kept`, later
  exact copies become `merged`.
- Set `merged_into` after insert with one `UPDATE` keyed on the kept row's
  `item_key`, because row ids do not exist before the insert.
- Tests: two windows returning the same item produce one kept row; merged rows
  point at the kept row; a re-run still replaces the book's items.
- No re-extraction and no historical cleanup. Existing rows stay; cleaning the
  current DB is a separate decision.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None at the main-spec level. This is a defect against the in-flight
`item-extraction-v2` change (`item-extraction` capability), so the change sets
`skip_specs: true`.

## Impact

- `lifekit/items/stage.py`
- `lifekit/items/consolidate.py`
- `tests/test_items.py`
- No schema change and no data migration; existing databases remain readable.
