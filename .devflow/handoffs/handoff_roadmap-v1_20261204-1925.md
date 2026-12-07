---
branch: roadmap-v1
head: 66e9d416d8e27ff4506be7940d6b875c53ec6409
base: main
pr:
status: in-progress
next: Label 60 `dyl` items and run `lifekit eval usefulness report` to check the ≥0.8 precision gate
---

# Handoff — v1 feed with comments: slices 0–3 done, 4–6 remain

## Goal

Build the v1 feed-with-comments product per `docs/product/ROADMAP.md`: one
screen (the feed), cards generated from a book, comments as the only action,
coach replies. Slice 0 made the app feed-only; slices 1–2 defined card types
and the book model; slice 3 now produces typed, grounded, de-duplicated,
usefulness-judged items. Slices 4–6 (card generation, feed, comments) remain.

## Done

- `v0.1` tag on `main` (PoC). (`4d6bd5f`)
- Slice 0 `feed-only-ui`: feed is the only page. (`43fee9e`)
- Slice 1 `card-types-v1`: five card types in TOML + loader. (`2edb0db`)
- Slice 2 `book-model-v1`: sections/passages/runs schema, structure stage,
  ingest/book CLI. (`da37244`)
- Archived `feed-only-ui`; scaffolded slices 3–6. (`df60505`)
- Completed the card-types-v1 API: Pydantic content models for all five types,
  `spec()`, `content_model()`, `card_type_for()`, `validate_card()`,
  `source_label()`; TOML gained `item_kinds` and `allowed_stances`. (`eff312e`)
- Slice 3 (1.1, 1.2): full D8 `items` table schema + index, `items.toml`
  config + loader. (`5ed1459`)
- Slice 3 pipeline: `prompts.py`, `extract.py` (windows + extraction call +
  per-type validation), `anchor.py`, `consolidate.py`, `judge.py`,
  `stage.py`, `evals/usefulness.py`, `lifekit eval usefulness label|report`
  CLI, `ingest --from items`. (`13c0fb5`)
- `init_db` now runs at the start of the items stage so fresh DBs work.
  (`f39a7ff`)
- Robustness: empty model responses in extraction/consolidation no longer
  abort the run; large insight lists chunk at 150. (`509c788`, `66e9d41`)
- Tests: `tests/test_items.py` (23 tests, stubbed provider). Docs updated:
  `docs/arch/testing.md` (146 tests), `docs/product/KANBAN.md` (slice 3 In
  progress, D4 closed). (`347aa5a`)
- Real extraction on a fresh DB (`Designing Your Life`, model
  `qwen3.8:27b-q4_K_M`) succeeded: 3,852 items — 547 kept · 399 merged ·
  357 not useful · 278 ungrounded · 2,271 invalid. (`/tmp/opencode/test3.db`)

## Not done

- Slice 3 eval gate: no labels yet; `report.md` not produced; precision
  unknown.
- 2,271 `rejected_invalid` items is suspiciously high — investigate content
  validation failures before trusting the slice.
- Slices 4 (`card-generation`), 5 (`feed-v1`), 6 (`card-comments`): proposals
  are drafts; no implementation.
- Slice 3 proposal not archived; task 4.2 summary not recorded in a handoff
  until now.

## Decisions and assumptions

| Decision | Reason |
|---|---|
| Keep precision target at 0.8 | User confirmed 2026-11-29. |
| Complete card-types-v1 API before slice 3 | Slice 3 task 2.3 depends on `content_model`/`validate_card`. |
| No PageIndex / external extraction framework | It is RAG retrieval, not typed extraction; conflicts with local-first. Custom pipeline kept. |
| `run_id` typed INTEGER | Actual `runs.id` is INTEGER; the design doc said TEXT. |
| No whole-book context | Windows of ~6000 chars; parsing is PyMuPDF TOC → sections → paragraphs, no embeddings. |
| Robustness over abort | A single empty model response should not lose a long run; failures degrade to "keep, no merge". |

## Open questions

- Why are 2,271 items `rejected_invalid`? Check a sample of `reason` values in
  `/tmp/opencode/test3.db`; likely a schema/stance mismatch in the flat
  extraction prompt.
- Does the judge-gate pass at ≥0.8 on 60 labels, or does the rubric/prompt
  need work?
- Slices 4 and 6 on `roadmap-v1` or separate branches? (Slices 1–3 are already
  on `roadmap-v1`.)
- Should the `Designing Your Life` database live in `dogfood/` (needs a schema
  migration from the old PoC schema) or be regenerated?

## Next steps

1. Label 60 `dyl` items and run `lifekit eval usefulness report` to check the
   ≥0.8 precision gate.
2. If the gate fails, inspect `rejected_invalid` reasons and tune the
   extraction prompt/schema; re-run.
3. Implement slice 4 (`card-generation`) with human approval, then slice 5
   (`feed-v1`), slice 6 (`card-comments`).
4. Archive each proposal as its slice is implemented and tested.
5. Update `docs/arch/` and `AGENTS.md` only when a slice lands.

## Artifacts

- Roadmap: `docs/product/ROADMAP.md`
- Kanban: `docs/product/KANBAN.md`
- Proposals: `openspec/changes/{item-extraction-v2,card-generation,feed-v1,card-comments}/`
- Card-type design: `openspec/changes/card-types-v1/`
- Archived: `openspec/changes/archive/2026-11-27-feed-only-ui/`
- Tests: `tests/test_items.py`, `tests/test_card_types.py`
- Extraction DB: `/tmp/opencode/test3.db` (ephemeral; regenerate if gone)
- Commits: `eff312e`, `5ed1459`, `13c0fb5`, `f39a7ff`, `509c788`, `66e9d41`, `347aa5a`

## Suggested skills

- `openspec-apply-change` — when implementing a slice.
- `systematic-debugging` — for the `rejected_invalid` investigation.
- `verification-before-completion` — before claiming any slice done.

## How to check the state

- `git log --oneline main..roadmap-v1`
- `git status`
- `PYTHONPATH=. uv run pytest tests/ -q` (expect 1 known failure:
  `test_split_dyl_pdf`)
- `PYTHONPATH=. uv run pytest tests/test_items.py -v`
- `python -m lifekit book sections dyl` (on a DB with structure)
