# Proposal — ingest-integrity

## Why

Re-ingesting a book is broken in two independent ways, and section references
are unenforced.

- `DELETE FROM passages` raises `SQL logic error` even with no items: the
  `passages_ad`/`passages_au` triggers use FTS5's `'delete'` command on a
  normal contentful FTS table (`passages_fts` has no `content=''`). This is the
  same root cause as KANBAN D10 for `book_chunks_fts`.
- With the triggers removed, the same delete raises `FOREIGN KEY constraint
  failed` when any `kept` item references the passage, because
  `structure.ingest()` deletes passages but not items.
- `sections.id` is an unused surrogate. Every reference uses the composite key
  `(book_id, idx)`, but no foreign key enforces it. `structure.ingest()`
  reassigns `idx` on every run and leaves old items behind, so items can
  silently point at a different section with the same number.

The existing `dyl` database took a long time to build and must be preserved.
The fix therefore changes triggers and delete order only; it does not rebuild
tables or re-extract anything.

## What Changes

- Replace the passage and chunk FTS triggers with the correct pattern for a
  normal FTS5 table: insert on insert, `DELETE FROM ..._fts WHERE rowid =
  old.rowid` on delete/update. No `'delete'` command. This closes D10 too.
- Make structure re-ingest explicit: if the book has items, `lifekit ingest
  --book <id> --from structure` aborts non-zero and changes nothing. With
  `--replace`, it deletes that book's items first, then passages and sections,
  in one transaction. Policy decided 2026-12-04: abort by default, `--replace`
  to proceed. When slice 4 lands, the same guard must cover `cards`:
  a replace that deletes items must delete their cards too, or abort if cards
  exist.
- Enforce `(book_id, section_idx)` with `BEFORE INSERT` triggers on `passages`
  and `items`. An insert with no matching section fails with a clear error
  naming the missing key. No table rebuild.
- Document `sections.id` as unused and `(book_id, idx)` as the logical section
  key.
- Tests for delete/update of passages, abort and `--replace` re-ingest, and
  rejected orphan inserts.

## Capabilities

### New Capabilities

- `ingest-integrity`: safe re-ingest and enforced section references without
  rebuilding existing tables.

### Modified Capabilities

None at the main-spec level. The existing `book-ingest` requirements come from
the in-flight `book-model-v1` change; this change adds integrity behavior
around them rather than restating them.

## Impact

- `lifekit/db/schema.py` (trigger definitions and an idempotent trigger
  migration)
- `lifekit/books/structure.py` (delete order, `--replace` guard)
- `lifekit/__main__.py` (`ingest` flag)
- `tests/test_structure.py`, `tests/test_schema.py`
- Existing rows and ids are preserved. No re-extraction.
- The `items` stage and `structure` will enable `PRAGMA foreign_keys = ON` on
  their write connections so declared keys are real keys.
