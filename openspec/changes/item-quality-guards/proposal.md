# Proposal — item-quality-guards

## Why

The 2026-12-06 usefulness review sampled 28 items: 27 were useful (precision
0.92 on the 13 judge-kept items). Two quality problems remain, and both get
worse once slice 4 turns every kept item into a card:

- **The same idea survives more than once.** The reviewed run has 103 kept rows
  that share an `item_key`, and one title appears 13 times. That run predates
  the 2026-12-04 exact-key guard, which merges identical quotes on a fresh run.
  But the same idea phrased differently still survives: book consolidation is a
  per-type model call fed only `title | summary` (truncated to 200 chars), so
  it never sees the quote or the whole content, and it misses repeats.
- **An item can carry no clear intention.** The review's `None` practice card
  was a labeler display bug — practice content stores `purpose` and `steps`,
  and the labeler only prints `summary` — but a card built from empty or
  generic content must never reach the feed either.

Why now: dedupe before cards avoids duplicate cards and wasted question calls,
and the labeler fix makes the next review show what the card actually shows.

## What Changes

- Add a deterministic cross-book dedupe pass after book consolidation and
  before the judge: fingerprint of `card_type` + normalized title + normalized
  content. Keep the earliest copy by reading order; later copies become
  `merged` and link `merged_into` to the kept row. A second, conservative pass
  merges near-duplicates of the same type (token-set similarity). No model
  call.
- Add a clarity guard before an item is stored. Reject empty or placeholder
  content per type (status `rejected_invalid`, reason starts `unclear`):
  practice needs a real purpose and at least one step; habit needs behavior and
  cadence; reflect needs a real prompt; insight needs a body and
  `why_it_matters`.
- Make the eval labeler print the fields the card shows per type
  (`purpose`/`steps`, `behavior`/`cadence`/`how_to_start`, `prompt`,
  `body`/`why_it_matters`) instead of `summary`.
- Tests for exact and near-duplicate merges (including repeats in different
  chapters), `merged_into` links, unclear content rejection, and labeler
  output.

Not changing: `item_key` stays quote-based (A28 card ids depend on the quote).
Dedupe changes `status` and `merged_into` only. No re-extraction in this
change; it applies to the next items run.

## Capabilities

### New Capabilities

- `item-quality`: one stored item per repeated idea per book, no item without
  clear content, and a review view that shows the content the card shows.

### Modified Capabilities

None. The requirements come from the in-flight `item-extraction-v2` change;
this adds guards around them.

## Impact

- `lifekit/items/stage.py` (run dedupe and clarity guard in order),
  new `lifekit/items/dedupe.py`, `lifekit/items/consolidate.py` (feed content,
  not just title/summary), `lifekit/evals/usefulness.py` (labeler fields).
- Tests: `tests/test_item_quality.py` (or extend `tests/test_items.py`).
- Depends on: `item-extraction-v2` (in flight). `card-generation` benefits from
  the cleaner input.
- No schema change, no data migration; existing rows are untouched.
