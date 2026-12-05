# Tasks — fix-item-duplication

## 1. Fix accumulation

- [x] 1.1 Move `all_items.extend(section_items)` out of the `for w in windows` loop, to after chapter consolidation and position assignment. Verify a test with two windows returning the same item stores one row.
- [x] 1.2 Add the deterministic exact-key guard before `consolidate_book()`: first `item_key` stays `kept`, later exact copies become `merged`. Verify a fixture with three identical candidates yields one `kept` and two `merged`.

## 2. Fix links

- [x] 2.1 Set `merged_into` after insert with the single `UPDATE` from design D3. Verify every `merged` row points at the `kept` row's id and `kept` rows keep `merged_into` NULL.
- [x] 2.2 Re-run `tests/test_items.py`; verify "re-run replaces items" and the judge/eval tests still pass.

## 3. Docs

- [x] 3.1 Add a read-only duplicate query to `docs/arch/testing.md` (group `items` by `book_id, item_key` and count `kept` rows over 1) and update the test count. Verify the query returns zero rows on the new test fixture.

## Workflow follow-up

- Present the before/after row counts to the human before archiving.
- Do not delete existing duplicate rows; a cleanup needs its own approval.
- Archive the change after the fix is verified.
