# Tasks — ingest-integrity

## 1. FTS triggers

- [x] 1.1 Replace `passages_ai/au/ad` and `book_chunks_ai/au/ad` with the normal-FTS trigger pattern from design D1, and recreate them in `init_db()` after `DROP TRIGGER IF EXISTS`. Verify a temp-DB test inserts, updates, and deletes a passage and a chunk without error and that search returns the expected text.
- [x] 1.2 Verify an existing populated DB still reports the same row counts and ids after `init_db()`, and that the new trigger SQL is present in `sqlite_master`.

## 2. Re-ingest guard

- [x] 2.1 Make `structure.ingest()` count the book's items and abort with a clear message when items exist and `--replace` is absent. Verify a test asserts the command exits non-zero and leaves items, passages, and sections unchanged.
- [x] 2.2 Add `--replace` to `lifekit ingest` and delete the book's items before passages and sections in one transaction. Verify a test asserts items are gone, the structure is rebuilt, and the command exits 0.

## 3. Section references

- [x] 3.1 Add `BEFORE INSERT` triggers on `passages` and `items` that reject a `(book_id, section_idx)` with no matching section and name the key. Verify tests for an orphan item, an orphan passage, and a valid reference.
- [x] 3.2 Set `PRAGMA foreign_keys = ON` in the items stage connection. Verify `tests/test_items.py` passes and a dry run on a copy of the real DB inserts items without a foreign-key error.
- [x] 3.3 Document `sections.id` as unused and `(book_id, idx)` as the logical key in `docs/arch/README.md`; verify the wording matches the schema.

## 4. Docs and verification

- [x] 4.1 Mark KANBAN D10 fixed with the root cause (contentful FTS table), update the test map and count in `docs/arch/testing.md`, and verify the full suite shows only the known `test_split_dyl_pdf` failure.
- [x] 4.2 Run the section-reference audit query on a copy of the real DB and record the orphan count. Do not modify `dogfood/lifekit.db` or `/tmp/opencode/test3.db`.

## Workflow follow-up

- When slice 4 lands, extend the `--replace` guard and tests to `cards` (delete cards before items, or abort when cards exist).
- Archive the change after the fix is verified.
