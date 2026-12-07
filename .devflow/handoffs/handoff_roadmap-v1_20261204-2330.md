---
branch: roadmap-v1
head: f6b603f6b1966f7b45d05d830df161cb91bb9454
base: main
pr:
status: in-progress
next: Implement the approved item-extraction-prompt-alignment change, then ingest-integrity (policy A); card source metadata agreed for slice 4/6
---

# Handoff — slice 3 shipped; next: prompt alignment + ingest integrity

## Goal

Build the v1 feed-with-comments product per `docs/product/ROADMAP.md`. Slices 0–3 are shipped; slices 4–6 (card generation, feed, comments) remain. This session shipped slice 3 (`item-extraction-v2`) and archived it, plus the approved `fix-item-duplication` fix.

## Done this session

- **Shipped slice 3 (`item-extraction-v2`)** — archived at `openspec/changes/archive/2026-12-04-item-extraction-v2/`:
  - `items` table + indexes in `lifekit/db/schema.py`
  - Config `lifekit/items/items.toml` (window 6000 chars, overlap 1, judge threshold 4, precision target 0.8)
  - Window building with 1-passage overlap (`lifekit/items/extract.py`)
  - Flat extraction schema + prompt + 3-attempt retry (`lifekit/items/prompts.py`)
  - Per-type content validation + activity-stance rule (`lifekit/items/extract.py:validate_candidate`)
  - Quote anchoring with `normalize_ws` (cross-passage, invented quote rejection) (`lifekit/items/anchor.py`)
  - Chapter + book consolidation with group rules (`lifekit/items/consolidate.py`)
  - Usefulness judge with rubric, batches of 10, single retry (`lifekit/items/judge.py`)
  - Stage wiring: item keys, positions, replace-in-one-transaction, pacing, summary line (`lifekit/items/stage.py`)
  - Usefulness eval: `lifekit eval usefulness label|report` with sampling, labelling loop, resume, report + gate (`lifekit/evals/usefulness.py`)
  - 31 tests in `tests/test_items.py` (all pass except known `test_split_dyl_pdf`)
  - Docs: D1 diagram + item statuses in `docs/arch/README.md`, eval commands in `AGENTS.md`, D4 fixed in KANBAN, test count updated to 134 in `docs/arch/testing.md`

- **Shipped `fix-item-duplication`** — archived at `openspec/changes/archive/2026-12-04-fix-item-duplication/`:
  - Moved `all_items.extend(section_items)` out of the window loop
  - Added deterministic exact-key guard before book consolidation
  - `merged_into` set after insert with single `UPDATE`
  - Test verifies three identical candidates → 1 kept + 2 merged pointing at it

- **Updated KANBAN**: slice 3 moved to Done; D4 marked fixed; test count 134; removed in-progress slice 3 row

## Key findings

### 1. Item duplication fix confirmed (D11)
Root cause was the one-line indentation bug in `lifekit/items/stage.py` (extend inside window loop). Fixed and tested. The fix-item-duplication change is complete and archived.

### 2. Three OpenSpec changes approved, ready to implement
All three validated with `openspec validate --strict`:

| Change | Decision |
|--------|----------|
| `item-extraction-prompt-alignment` | Approved 2026-12-04. Makes `EXTRACT_SYSTEM` match validator (insight needs body+why_it_matters ≤80 words, habit cadence daily/weekly, reflect needs prompt, exercise 1-12 steps). Adds drift-guard test. |
| `ingest-integrity` | Approved 2026-12-04, **policy A** (abort re-ingest when items exist; `--replace` deletes items → passages → sections in one transaction). Fixes FTS delete trigger bug and referential integrity. |
| `quote-grounding-citations` | Draft, deferred until after usefulness gate. Fixes `find_anchor` window-boundary quotes and stores offsets. |

### 3. Card source metadata agreed (2026-12-04)
- Card must carry **structured, ready-made information** for render and chat context
- `card-generation` (slice 4): shows book title + chapter in `SourceLabel`
- `card-comments` (slice 6): puts same book title + chapter first in coach context block
- "Where inside the chapter" (offsets, highlight) is optional → `quote-grounding-citations`

### 4. Re-ingest policy decided: Policy A
- Abort by default when book has items
- `--replace` deletes items, then passages, then sections in one transaction
- `--from items` unaffected
- When slice 4 lands, same guard must delete cards before items (or abort when cards exist)

## Decisions and assumptions

| Decision | Reason |
|----------|--------|
| Keep existing `dyl` database | Long model run to build; no changes re-extract or rebuild tables |
| Two items-stage defects separate changes | Different mechanisms (prompt vs loop bug), independently testable |
| FTS + re-ingest + section refs one change | Same operation and trigger layer |
| Items-stage fixes use `skip_specs: true` | Capability exists only in in-flight `item-extraction-v2`; duplicate spec would collide at archive |
| Existing duplicate/invalid rows stay | No historical cleanup without explicit approval |
| Precision target 0.8 | Confirmed by human 2026-11-29 |
| Card source is structured metadata | Approved 2026-12-04 |

## Open questions

1. Does slice 4 show only book title + chapter, or also "where inside the chapter"? Title + chapter agreed; highlight needs `quote-grounding-citations`.
2. `docs/arch/testing.md` said 146 tests; collection reports 134. Reconcile when touching test map next.
3. The two approved changes and KANBAN update are **uncommitted** as of this handoff. Commit them after review.

## Next steps

1. **Implement `item-extraction-prompt-alignment`** (approved). Add per-kind requirements to `EXTRACT_SYSTEM` and the drift-guard test. Then run **one section** on a copy of the real DB against home Ollama and compare invalid rate with 2,271. Do not touch `test3.db` or `dogfood/lifekit.db`.
2. **Implement `ingest-integrity`** (approved, policy A). Abort by default when book has items; `--replace` deletes items before passages and sections. Must land before any structure re-run or slice 4.
3. **After the fixes, run the usefulness gate**: label 60 items and run `lifekit eval usefulness report dyl`. The eval is keyed by `item_key` and already dedupes, so it can run on the current DB; a fresh run on a copy is cleaner.
4. **Carry the card source decision into slice 4/6**: `card-generation` shows book title + chapter in `SourceLabel`; `card-comments` puts them first in coach context. Only "where inside the chapter" needs `quote-grounding-citations`; defer that until after the gate.
5. **Commit the proposals, KANBAN update, and this handoff** after review.
6. Then continue with slice 4 (`card-generation`), slice 5 (`feed-v1`), slice 6 (`card-comments`).

## Artifacts

- Archived: `openspec/changes/archive/2026-12-04-fix-item-duplication/`, `openspec/changes/archive/2026-12-04-item-extraction-v2/`
- Approved proposals: `openspec/changes/{item-extraction-prompt-alignment,ingest-integrity,quote-grounding-citations}/`
- Kanban: `docs/product/KANBAN.md`
- Tests: `tests/test_items.py` (31 tests)
- Dogfood DB: `dogfood/lifekit.db` (modified in working tree; do not commit data by accident)
- Slice specs: `openspec/changes/item-extraction-v2/` (archived), `openspec/changes/book-model-v1/`
- Latest commits: `f6b603f` (tests), `66e9d41` (consolidation fix)

## Suggested skills

- `openspec-apply-change` — implement an approved change.
- `test-driven-development` — for the two approved defect fixes.
- `systematic-debugging` — if the prompt fix does not move the invalid rate.
- `verification-before-completion` — before claiming a fix is done.

## How to check the state

- `git log --oneline main..roadmap-v1`
- `git status` (expect the three proposals, KANBAN, and handoff uncommitted)
- `PYTHONPATH=. uv run pytest tests/ -q` (expect 1 known failure: `test_split_dyl_pdf`)
- `openspec list`
- `openspec validate <change> --strict` for each new change
- `python -m lifekit book sections dyl` (on a DB with structure)