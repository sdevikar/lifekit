---
branch: roadmap-v1
head: f6b603f6b1966f7b45d05d830df161cb91bb9454
base: main
pr:
status: in-progress
next: Implement the approved fix-item-duplication change first, then item-extraction-prompt-alignment, then ingest-integrity (policy A approved); card source metadata agreed for slice 4/6
---

# Handoff — item fixes approved; ingest policy decided

## Goal

Build the v1 feed-with-comments product per `docs/product/ROADMAP.md`. Slices
0–2 are shipped, slice 3's implementation and tests are done, and slices 4–6
(card generation, feed, comments) remain. This session reviewed the slice-3
output, found five defects, and wrote four OpenSpec changes for them.

## Done this session

- Committed and pushed `tests/test_items.py` (23 tests) as `f6b603f`. Verified
  `origin/roadmap-v1` contains it.
- Reviewed the real slice-3 run in `/tmp/opencode/test3.db`:
  3,852 candidate rows, 614 distinct `item_key`s.
- Wrote and validated four OpenSpec changes (all pass `openspec validate
  --strict`):
  - `fix-item-duplication/` — approved 2026-12-04.
  - `item-extraction-prompt-alignment/` — approved 2026-12-04.
  - `ingest-integrity/` — approved 2026-12-04; policy A (abort by default,
    `--replace` to proceed).
  - `quote-grounding-citations/` — draft, deferred until after the eval gate.
- Updated `docs/product/KANBAN.md`: moved slices 0–2 to Done, marked slice 3
  in progress, added the hardening proposals, refreshed D10, added D11–D14,
  and recorded the open questions.
- Corrected the duplication diagnosis: the cause is a one-line indentation bug,
  not the overlap design (details below).

## Key findings

### 1. Item duplication (D11)

`lifekit/items/stage.py`:

```python
for w in windows:
    ...
    section_items.append(item)
    all_items.extend(section_items)   # inside the window loop
```

Every window re-adds all prior `section_items`, and the same dict object is
inserted once per repetition. Evidence:

- 3,852 rows, 614 distinct keys.
- `kept`: 547 rows, 120 distinct keys (up to 13 copies).
- `merged`: 399 rows, `merged_into` NULL on all of them, because it is read
  from `kept_item["id"]` before rows exist.

Fix in `fix-item-duplication`: move the extend out of the loop, add an exact
`item_key` guard, set `merged_into` with one `UPDATE` after insert.

### 2. Prompt/validator mismatch (D12)

- 2,271 of 3,852 candidates are `rejected_invalid`.
- 2,100 of those cite a missing `why_it_matters`; it is present in only 1,078
  of 3,238 insight rows.
- `InsightContent` requires `body` + `why_it_matters`; `validate_card` caps the
  body at 80 words; `HabitContent` allows only `daily`/`weekly`;
  `ReflectContent` requires `prompt`. `EXTRACT_SYSTEM` calls all content
  fields "optional" and states none of those limits.

Fix in `item-extraction-prompt-alignment`: make the per-kind requirements
explicit and add a drift-guard test derived from the content models.

### 3. Re-ingest and referential integrity (D10, D13)

- `DELETE FROM passages` raises `SQL logic error` even with no items:
  `passages_ad`/`passages_au` use FTS5's `'delete'` command on a normal
  contentful FTS table (`passages_fts` has no `content=''`). Same root cause as
  D10 for `book_chunks_fts`.
- With the triggers dropped, the delete raises `FOREIGN KEY constraint failed`
  when a `kept` item references the passage, because `structure.ingest()`
  deletes passages but not items.
- `sections.id` is unused. References use `(book_id, idx)` with no foreign key;
  `structure.ingest()` reassigns `idx` and leaves old items, so items can
  silently point at a different section with the same number.

These are one change (`ingest-integrity`) because they all surface through the
same re-ingest path and trigger layer.

### 4. Grounding and citation (D14)

`find_anchor` searches only the current window, so a quote spanning more than
one passage across a window boundary is rejected as `rejected_ungrounded`
(278 such rows in the run; exact share unknown). It stores only the first
passage, with no offsets. `quote-grounding-citations` fixes this.

Important clarification: **the book name on a card does not need this change.**
`items.book_id → books.title` already provides it. The citation change is for
showing *where* in the book a quote sits (chapter/passage/highlight).

Agreed 2026-12-04: the card must carry its source as **structured, ready-made
information** so both the rendered card and a chat with the card in context can
use it. `card-generation` (slice 4) shows the book title and chapter in
`SourceLabel`; `card-comments` (slice 6) puts the same book title and chapter
first in the coach context block. The "where inside the chapter" (offsets,
highlight) is still optional and remains `quote-grounding-citations`.

## Decisions and assumptions

| Decision | Reason |
|---|---|
| Keep the existing `dyl` database | It took a long model run to build. None of the four changes re-extracts or rebuilds tables. |
| Two items-stage defects are separate changes | Different mechanisms (prompt vs loop bug), independently testable and revertable. |
| FTS + re-ingest + section refs are one change | Same operation and trigger layer; splitting would edit the same code path twice. |
| Items-stage fixes use `skip_specs: true` | The `item-extraction` capability exists only in the in-flight `item-extraction-v2` change; a duplicate spec would collide at archive. |
| Existing duplicate/invalid rows stay | No historical cleanup without explicit approval. |
| Precision target is 0.8 | Confirmed by the human 2026-11-29. |
| Re-ingest policy A | Approved by the human 2026-12-04: abort by default, `--replace` to proceed. |
| Card source is structured metadata | Approved 2026-12-04: book title and chapter are ready-made for render and for chat context, not parsed out of `card_ui`. |

## The re-ingest policy (decided: A)

"Re-ingest" means re-running the `structure` stage for a book: the PDF is read
again and `sections`/`passages` are deleted and rebuilt. Today `items` are left
untouched, so they can point at stale section indexes. The policy decides what
happens to dependent rows.

- **A. Abort by default; require `--replace`** — **DECIDED 2026-12-04.** A
  routine re-run cannot silently destroy the expensive items. Explicit
  `--replace` deletes the book's items first, then passages and sections, in one
  transaction. Running only the items stage (`--from items`) is unaffected.
- **B. Always delete dependent items automatically.** Rejected: silent data
  loss on a typo or routine re-run.
- **C. Never allow structure re-ingest once items exist.** Rejected: blocks
  legitimate fixes such as a TOC correction or `set-kind` changes.
- **D. Version the structure and keep old items attached to the old version.**
  Rejected for now: adds a version table and migration; overkill.

When slice 4 lands, the same guard must delete cards before items (or abort when
cards exist).

## Open questions

- Does slice 4 show only the book title and chapter, or also *where inside the
  chapter*? Title and chapter are agreed; the highlight needs
  `quote-grounding-citations`.
- `docs/arch/testing.md` says 146 tests; `pytest --collect-only` reports 126.
  The KANBAN now says 126. Reconcile the test map when touching it next.
- The proposals, KANBAN edit, and this handoff are **uncommitted** as of this
  handoff. Commit them after review.

## Next steps

1. **Implement `fix-item-duplication`** (approved). Move the extend out of the
   loop, add the exact-key guard, set `merged_into` after insert. Verify with
   `uv run pytest tests/test_items.py -q` and a two-window fixture that stores
   one row. Do not clean the existing DB.
2. **Implement `item-extraction-prompt-alignment`** (approved). Add the
   per-kind requirements to `EXTRACT_SYSTEM` and the drift-guard test. Then run
   **one section** on a copy of the real DB against home Ollama and compare the
   invalid rate with 2,271. Do not touch `test3.db` or `dogfood/lifekit.db`.
3. **Implement `ingest-integrity`** (approved, policy A). Abort by default when
   the book has items; `--replace` deletes items before passages and sections.
   This must land before any structure re-run or slice 4.
4. **After the fixes, run the usefulness gate**: label 60 items and run
   `lifekit eval usefulness report dyl`. The eval is keyed by `item_key` and
   already dedupes, so it can run on the current DB; a fresh run on a copy is
   cleaner.
5. **Carry the card source decision into slice 4/6.** `card-generation` shows
   the book title + chapter in `SourceLabel`; `card-comments` puts them first in
   the coach context. Only "where inside the chapter" needs
   `quote-grounding-citations`; defer that until after the gate.
6. **Commit the proposals, KANBAN update, and this handoff** after review.
7. Then continue with slice 4 (`card-generation`), slice 5 (`feed-v1`), slice 6
   (`card-comments`).

## Artifacts

- Proposals: `openspec/changes/{fix-item-duplication,item-extraction-prompt-alignment,ingest-integrity,quote-grounding-citations}/`
- Kanban: `docs/product/KANBAN.md`
- Tests: `tests/test_items.py` (commit `f6b603f`)
- Extraction DB: `/tmp/opencode/test3.db` (ephemeral; do not modify)
- Dogfood DB: `dogfood/lifekit.db` (modified in the working tree; do not commit
  data by accident)
- Slice specs: `openspec/changes/item-extraction-v2/`,
  `openspec/changes/book-model-v1/`
- Latest commits: `f6b603f` (tests), `66e9d41` (consolidation fix)

## Suggested skills

- `openspec-apply-change` — implement an approved change.
- `test-driven-development` — for the two approved defect fixes.
- `systematic-debugging` — if the prompt fix does not move the invalid rate.
- `verification-before-completion` — before claiming a fix is done.

## How to check the state

- `git log --oneline main..roadmap-v1`
- `git status` (expect the proposals, KANBAN, and handoff uncommitted)
- `PYTHONPATH=. uv run pytest tests/ -q` (expect 1 known failure:
  `test_split_dyl_pdf`)
- `openspec list`
- `openspec validate <change> --strict` for each new change
- `python -m lifekit book sections dyl` (on a DB with structure)
