---
branch: roadmap-v1
head: 6af662090de28b0d37816502a229c053281331f2
base: main
pr:
status: in-progress
next: Implement ingest-integrity (policy A), then run the usefulness gate
---

# Handoff — prompt alignment shipped; next: ingest integrity

## Goal

Build the v1 feed-with-comments product per `docs/product/ROADMAP.md`. Slices
0–3 are done; slices 4–6 (card generation, feed, comments) remain. This
session reviewed and shipped `item-extraction-prompt-alignment` and committed
the slice-3 archives and hardening proposals.

## Done

- **Shipped `item-extraction-prompt-alignment`** — archived at
  `openspec/changes/archive/2026-12-05-item-extraction-prompt-alignment/`.
  - `EXTRACT_SYSTEM` now states the required content fields per kind:
    insight `body` (≤80 words) + `why_it_matters`; practice `purpose` + `steps`
    (1–12); habit `behavior` + `cadence` (`daily`/`weekly`) + `how_to_start`;
    reflect `prompt`.
  - Drift guard in `tests/test_items.py` derives required fields from the card
    content models and asserts each appears in the prompt.
  - Measured on one section of a DB copy: invalid rate **59.0% → 5.5%**
    (110 candidates, 6 invalid, all missing `why_it_matters`). Model also
    changed (`qwen4:35b-a3b`), so this is not a pure prompt-only effect. See
    `.devflow/analysis/prompt-alignment-measurement-20261205.md`.
- **Finished the uncommitted slice-3 fixes** in `lifekit/items/`:
  - 3-attempt extract retry on empty/malformed JSON.
  - One row per candidate; deterministic exact-key guard before book
    consolidation.
  - `merged_into` now links both exact copies and model-consolidated items to
    their kept row (previously only exact-key copies linked). New stage test
    covers a model merge with different quotes.
- **Committed and pushed** two commits on `roadmap-v1`:
  - `68a9630` Items: align extraction prompt with validation; link every
    merged row.
  - `6af6620` Docs: archive slice 3 fixes and approve v1 hardening changes.
- **Archived** `item-extraction-v2`, `fix-item-duplication`, and
  `item-extraction-prompt-alignment`.
- **Updated KANBAN**: D11 and D12 marked fixed with causes and numbers; test
  count reconciled to 136 collected (135 pass, 1 known fail); "Now" lists only
  `ingest-integrity` and the deferred `quote-grounding-citations`.
- **Added** the approved `ingest-integrity` change and the
  `quote-grounding-citations` draft; recorded the card source metadata
  decision in `card-generation` and `card-comments`.

## Not done

- `ingest-integrity` (approved, policy A) — no code yet.
- `quote-grounding-citations` — draft; deferred until after the usefulness gate.
- Usefulness gate — needs a human to label at least 60 `dyl` items and run the
  report. No labels exist yet.
- Slices 4–6: `card-generation`, `feed-v1`, `card-comments`.
- Re-ingesting structure is still unsafe until `ingest-integrity` lands.

## Decisions and assumptions

| Decision | Reason |
|----------|--------|
| Prompt table is the contract; validator stays strict | The flat JSON schema cannot express per-kind requirements, and relaxing models would lower the usefulness bar. |
| Keep the question row in the prompt marked "derived later, not extracted" | Questions are generated in slice 4, not extracted; the drift guard still covers the question content model. |
| Extend `merged_into` to model merges, not just exact copies | A model merge can join items with different quotes, so keying only on `item_key` left those rows NULL. Use a transient `merged_into_key` and link after insert. |
| Archive prompt alignment with `--skip-specs` | The capability lives in the in-flight `item-extraction-v2` spec; this change only made the code meet it. |
| Existing `dyl` rows stay untouched | The prompt applies to the next items run; no re-extraction without approval. |
| `dogfood/lifekit.db` stays uncommitted | It is modified in the working tree; the measurement used a copy. Do not commit data. |
| Set `PYTHONPATH=.` when running the full suite | `tests/test_card_types.py` imports `lifekit` before any path shim; without it collection fails. |

## Open questions

1. Run the usefulness gate on the current `dogfood/lifekit.db`, or on a fresh
   items run after `ingest-integrity`? The current DB predates the dedupe and
   prompt fixes, so a copy with a fresh items run is cleaner but costs a long
   model run.
2. Does slice 4 need "where inside the chapter" now, or only book title +
   chapter? Title + chapter are agreed; offsets are deferred to
   `quote-grounding-citations`.
3. Should the modified `dogfood/lifekit.db` be kept locally, restored, or
   replaced by a fresh run? Do not commit it either way.

## Next steps

1. **Implement `ingest-integrity`** (approved, policy A): correct FTS5
   delete/update triggers, abort structure re-ingest when items exist,
   `--replace` deletes items → passages → sections in one transaction, and
   `BEFORE INSERT` guards for `(book_id, section_idx)`.
2. **Run the usefulness gate**: label at least 60 `dyl` items with
   `lifekit eval usefulness label dyl`, then
   `lifekit eval usefulness report dyl`; record PASS/FAIL (precision ≥ 0.8).
3. **Slice 4 — `card-generation`**: one card per kept item, code builds the
   OpenUI program, `SourceLabel` shows book title + chapter from
   `book_id`/`section_idx`.
4. **Slice 5 — `feed-v1`**, then **slice 6 — `card-comments`** (coach context
   starts with book title + chapter).
5. **Decide `quote-grounding-citations`** after the gate: keep only if the UI
   needs highlight offsets.

## Artifacts

- Archived: `openspec/changes/archive/2026-12-05-item-extraction-prompt-alignment/`,
  `openspec/changes/archive/2026-12-04-item-extraction-v2/`,
  `openspec/changes/archive/2026-12-04-fix-item-duplication/`
- Approved change: `openspec/changes/ingest-integrity/`
- Deferred draft: `openspec/changes/quote-grounding-citations/`
- Measurement: `.devflow/analysis/prompt-alignment-measurement-20261205.md`
- Kanban: `docs/product/KANBAN.md`
- Tests: `tests/test_items.py` (33 tests)
- Commits: `68a9630`, `6af6620` (pushed to `origin/roadmap-v1`)
- Local test DBs: `/tmp/opencode/prompt-alignment-test.db` (measurement copy),
  `/tmp/opencode/test3.db` (baseline, untouched)

## Suggested skills

- `openspec-apply-change` — implement `ingest-integrity`.
- `test-driven-development` — trigger and re-ingest guard tests first.
- `systematic-debugging` — FTS5 trigger behavior if the delete path still fails.
- `verification-before-completion` — before marking the change complete.
- `ponytail` — keep the trigger migration additive, no table rebuild.

## How to check the state

- `git log --oneline main..roadmap-v1`
- `git status` (expect `.gitignore`, `opencode.json`, `dogfood/lifekit.db`,
  `docs/arch/er.md` uncommitted; `.devflow/` and `.opencode/` ignored/untracked)
- `PYTHONPATH=. uv run pytest tests/ -q` (expect 135 pass, 1 known fail
  `test_split_dyl_pdf`)
- `openspec list` (only `ingest-integrity` and `quote-grounding-citations`
  remain from the hardening set)
- `openspec validate ingest-integrity --strict`
