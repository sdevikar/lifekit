# Design — quote-grounding-citations

## Context

See `proposal.md` → Why. In `lifekit/items/stage.py`, the stage already has the
full `passages` list for the top-level body section (its own passages plus its
descendants). `build_windows()` cuts that list into windows. Grounding currently
calls `anchored(quote, " ".join(window))` and `find_anchor(quote, window)`, so a
quote is limited to the current window.

`find_anchor()` builds `" ".join(normalize_ws(text) for each passage)` and a
char-to-passage map by walking, but the map and the joined string can disagree
around separators.

## Goals / Non-Goals

**Goals:**
- Ground every real quote in the item's section, regardless of window edges.
- Store a citation span that can be re-read exactly.

**Non-Goals:**
- No page-level highlight; section page ranges already exist.
- No re-extraction or backfill of existing items.
- No change to what the model sees (still a window).

## Decisions

### D1. Ground against the section, not the window

Pass the section's full passage list to grounding. A quote that exists in the
section is grounded even if the model saw it across a window boundary. A quote
that appears nowhere in the section stays `rejected_ungrounded`.

Alternative: ground against the window plus one neighbor passage. Rejected as
an ad-hoc rule that still misses longer spans. Alternative: ground against the
whole book. Rejected: slower and can match a different chapter.

### D2. One normalized string defines offsets

Define the section's normalized text as:

```python
" ".join(normalize_ws(text) for _, text in passages)
```

`quote_char_start` and `quote_char_end` are offsets into that string.
`passage_id` remains the start passage for compatibility; add
`quote_end_passage_id` for the end. A single helper computes the start/end
passages and offsets from the same string, so attribution cannot drift from
the offsets.

Alternative: store offsets relative to each passage. Rejected: a quote can span
passages, so a single section-relative range is simpler.

### D3. Additive columns, no rebuild

`init_db()` checks `PRAGMA table_info(items)` and runs `ALTER TABLE items ADD
COLUMN` for `quote_end_passage_id TEXT`, `quote_char_start INTEGER`, and
`quote_char_end INTEGER`. Existing rows get NULL.

Alternative: rebuild `items`. Rejected: the current DB is expensive and the
columns are optional.

### D4. Keep the start-passage anchor

Existing readers use `passage_id`; do not rename or repurpose it. New readers
that need a span use the end passage and offsets, and fall back to
`passage_id` when the new fields are NULL.

## Risks / Trade-offs

- [Offsets depend on normalization] → the round-trip test pins the definition.
- [Old items have NULL citation fields] → accepted; readers must handle NULL.
- [Section-wide grounding accepts a quote not shown to the model] → accepted:
  the quote is still real text from the item's section, which is the grounding
  contract.
- [Long sections make the string search slower] → linear search over section
  text is negligible next to a model call.

## Migration Plan

Add the three columns in `init_db()`; no backfill, no rebuild. Rollback leaves
the unused columns in place; dropping them would require a table rebuild, which
this change avoids.
