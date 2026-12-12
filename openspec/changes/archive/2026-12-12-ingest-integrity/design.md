# Design — ingest-integrity

## Context

See `proposal.md` → Why. Constraints and current state:

- `passages_fts` and `book_chunks_fts` are normal contentful FTS5 tables
  (`fts5(text, content_rowid=id)` with no `content=`). The `'delete'` command
  is for external-content or contentless tables, so the current delete/update
  triggers fail with `SQL logic error`.
- `init_db()` runs `CREATE TRIGGER IF NOT EXISTS`, so an existing database
  keeps the broken triggers until they are explicitly dropped.
- `structure.ingest()` enables `PRAGMA foreign_keys = ON` and deletes passages
  before sections. It does not touch `items`.
- The items stage opens its own connection without enabling foreign keys.
- `sections.id` is unused. `(book_id, idx)` is the logical key, and `idx` is
  reassigned on every structure run.

## Goals / Non-Goals

**Goals:**
- Re-ingest structure without corrupting or silently orphaning items.
- Make passage search survive delete and update.
- Enforce section references without rebuilding the expensive existing DB.

**Non-Goals:**
- No table rebuild, no data backfill, no re-extraction.
- No automatic deletion of existing items.
- No change to how sections are read from the PDF.

## Decisions

### D1. Correct FTS triggers, recreated in place

Use the normal-FTS pattern:

```sql
CREATE TRIGGER passages_ai AFTER INSERT ON passages BEGIN
  INSERT INTO passages_fts(rowid, text) VALUES (new.rowid, new.text);
END;
CREATE TRIGGER passages_au AFTER UPDATE ON passages BEGIN
  DELETE FROM passages_fts WHERE rowid = old.rowid;
  INSERT INTO passages_fts(rowid, text) VALUES (new.rowid, new.text);
END;
CREATE TRIGGER passages_ad AFTER DELETE ON passages BEGIN
  DELETE FROM passages_fts WHERE rowid = old.rowid;
END;
```

Do the same for `book_chunks`, closing KANBAN D10. `init_db()` drops and
recreates these triggers so existing databases get the fix.

Alternative: convert the tables to external-content FTS (`content='passages'`,
`content_rowid='rowid'`) and rebuild the index. Rejected: a rebuild is more
risk than the trigger fix, and the standalone table already works.

### D2. Structure re-ingest is explicit

Approved 2026-12-04: abort by default, `--replace` to proceed.

`structure.ingest()` counts items for the book. With items present and no
`--replace`, raise a clear error and change nothing. With `--replace`, delete
the book's items first, then passages, then sections, in one transaction.

Alternative: always delete items on a structure re-run. Rejected: the current
DB is expensive, and a re-structure should be an explicit choice.

Note: `--from items` does not run the structure stage, so the guard does not
affect the common items re-run.

### D3. Section references enforced by triggers

Add `BEFORE INSERT` triggers on `passages` and `items`:

```sql
CREATE TRIGGER items_section_fk BEFORE INSERT ON items
WHEN NOT EXISTS (
  SELECT 1 FROM sections
  WHERE book_id = new.book_id AND idx = new.section_idx
)
BEGIN
  SELECT RAISE(ABORT, 'items: unknown section for book/index');
END;
```

The error message includes the book and index. This is additive and needs no
table rebuild.

Alternative: a composite foreign key
`(book_id, section_idx) REFERENCES sections(book_id, idx)`. Rejected for now
because SQLite can only add it by rebuilding `items`; the trigger gives the
same guarantee without touching rows.

### D4. Enable foreign keys on writer connections

Set `PRAGMA foreign_keys = ON` in the items stage connection, matching
`structure.ingest()`. This makes `items.run_id` and `items.passage_id` real
keys. Audit existing rows first; if orphans exist, leave them and decide
separately.

## Risks / Trade-offs

- [Trigger syntax fails on an older SQLite] → covered by a unit test that
  creates a temp DB and runs the insert/update/delete paths.
- [Existing DB has orphan rows] → the new triggers only guard inserts; they do
  not delete anything. A read-only audit query is documented in the tasks.
- [Enabling foreign keys breaks the items stage] → run the suite and a copy of
  the DB. The stage already inserts a run before items and only sets
  `passage_id` for grounded rows.
- [The default abort surprises a user] → the error names the item count and
  tells the user to pass `--replace`.
- [The guard goes stale once slice 4 adds `cards`] → extend the guard in the
  same change that adds cards; `--replace` must delete cards before items, or
  abort when cards exist.

## Migration Plan

1. `init_db()` drops and recreates the FTS triggers and adds the section
   triggers. Row counts and ids are unchanged.
2. Deploy the structure guard. A structure re-run now needs `--replace`; that
   is a deliberate, visible action.
3. Rollback: recreate the old triggers and remove the guard. The old triggers
   are broken, so rollback only makes sense as a code revert.

## Open Questions

None. The abort-by-default policy is the proposal's explicit choice.
