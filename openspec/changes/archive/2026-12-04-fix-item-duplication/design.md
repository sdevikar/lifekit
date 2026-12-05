# Design — fix-item-duplication

## Context

See `proposal.md` → Why. In `lifekit/items/stage.py` the loop is:

```
for w in windows:
    for c in cands:
        section_items.append(item)
    all_items.extend(section_items)   # inside the window loop
consolidate_chapter(..., section_items)
```

`section_items` accumulates across windows. Extending `all_items` after every
window re-adds every earlier item, and the same dict object is inserted once
per repetition. `merged_into` is set from `kept_item.get("id")`, but the
in-memory dicts have no `id`; rows are inserted only at the end.

## Goals / Non-Goals

**Goals:**
- One stored row per candidate per run.
- Correct `merged_into` links.
- Exact duplicates cannot survive even when the model's consolidation misses
  them.

**Non-Goals:**
- No historical cleanup: the current `dyl` database stays as it is.
- No change to the model's consolidation prompt.
- No schema change.

## Decisions

### D1. Accumulate once, after consolidation and positions

Move `all_items.extend(section_items)` out of the window loop, to after
`consolidate_chapter()` and the position assignment. The same dict objects are
extended, so statuses and positions are final.

Alternative: extend before consolidation. Rejected because book consolidation
should see final statuses, even though the objects are shared.

### D2. Deterministic exact-key guard before book consolidation

Walk `all_items` once and keep the first item per `item_key` (book, card type,
normalized quote). Later items with the same key become `merged` and carry an
in-memory reference to the first. The guard runs before `consolidate_book()`,
so only the survivors reach the model.

Alternative: a unique index on `(book_id, run_id, item_key)`. Rejected: it
would require a migration, and a key can legitimately appear as both `kept`
and `merged`; a code guard is enough and is directly testable.

### D3. Set `merged_into` after insert

Insert all rows, then run one update per book:

```sql
UPDATE items
SET merged_into = (
  SELECT k.id FROM items k
  WHERE k.book_id = items.book_id
    AND k.run_id  = items.run_id
    AND k.item_key = items.item_key
    AND k.status = 'kept'
  ORDER BY k.id LIMIT 1
)
WHERE book_id = ? AND status = 'merged';
```

Alternative: insert kept rows first and use `RETURNING id`. Rejected because
it complicates reading order and position handling. Alternative: change the
column to `merged_into_key TEXT`. Rejected: a schema change for no product
gain.

### D4. Leave existing duplicates alone

The current database keeps its rows. Document a read-only query so the
duplicate rate is visible, but do not delete anything. A one-time cleanup or a
re-extraction is a separate decision.

## Risks / Trade-offs

- [Two genuinely different items share an exact quote and card type] → by the
  product's key rule they are the same card; merging is correct.
- [The model already merged some duplicates] → the guard only sees `kept`
  items, so it cannot double-merge.
- [Existing duplicates remain] → accepted. Slice 4 must not assume the current
  DB is clean; the new code protects future runs.

## Migration Plan

None. Reverting the code restores the old behavior; no data changes.
