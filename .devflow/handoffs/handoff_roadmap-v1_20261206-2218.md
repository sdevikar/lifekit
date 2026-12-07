---
branch: roadmap-v1
head: c1b54508
base: main
pr:
status: in-progress
next: Human-check the card library, then start slice 5 (feed-v1)
---

# Handoff — slice 4 (card-generation) implemented

## Goal

Build the v1 feed-with-comments product per `docs/product/ROADMAP.md`. Slices
0–4 are done. Slice 4 (`card-generation`) stores code-built OpenUI cards for
kept items, plus one question card per chapter.

## Done

- Amended `card-generation` for the two design errors: `cards.run_id` is
  INTEGER (matches `runs.id`), and the installed OpenUI 1.1.1 already exports
  `createParser`, so no version bump. Added the guarded `cards` migration and
  named `npm run gen:openui`.
- Implemented the cards stage: `lifekit/cards/{render,generate,prompts,stage}.py`,
  the `cards` table migration in `lifekit/db/schema.py`, and
  `lifekit ingest --book <id> --from cards` with `--force`.
- Added the card library (`frontend/src/lib/cardLibrary.tsx`), shared
  `TextContent`/`Quote` (`openuiShared.tsx`), the generated card schema, and the
  Node parse check.
- Docs: D2 diagram + card library/parse check in `docs/arch/README.md`; test
  map and counts in `docs/arch/testing.md`; commands in `AGENTS.md`.
- Committed on `roadmap-v1`:
  - `93073ae` card-generation: implement slice 4 card pipeline
  - `c1b5450` card-generation: cover forced question regeneration
- Real dogfood run on `/tmp/opencode/lifekit-cards-dogfood.db`:
  `cards 133 (habit 5 · insight 60 · practice 54 · question 13 · reflect 1) · retired 0 · collided 427 · questions 13 (reused 0, failed 0) · model calls 13`
  A second run reused all 13 questions with 0 model calls.
- Tests: 159 pass, 1 known fail (`test_split_dyl_pdf`, hardcoded VM path).
  `make lint` passes; `npx next build` and `npx eslint src` pass.

## Decisions and assumptions

| Decision | Reason |
|----------|--------|
| Live DB has 547 kept items but only 120 distinct item keys | It predates the exact-key guard. The stage keeps the lower position and reports `collided 427`; a fresh items run is still pending. |
| `--force` on the ingest CLI regenerates questions | The design named `--force`; `--replace` stays for the structure re-ingest guard. |
| `npx --yes tsx` runs `gen_openui_prompt.ts` | It imports `.tsx`; no dependency added. |
| Question cards label `SourceLabel("LifeKit question", chapter)` | Matches the spec scenario; normal cards show the book title. |
| Migration copies old scaffold rows with placeholder source fields | The table is empty everywhere, but no row is dropped. |

## Not done

- Human visual check of the card library (no page renders it until slice 5).
- Slice 5 `feed-v1`, slice 6 `card-comments`.
- Archive `ingest-integrity` and `card-generation` after merge.
- Fresh items run; the live DB still has pre-fix duplicates.
- The old handoff `.devflow/handoffs/handoff_roadmap-v1_20261206-1409.md` is
  now stale; this file replaces it.

## Next steps

1. **Human-check the card library** at phone and desktop width when a page
   renders it (slice 5); `npm run gen:openui` is the only code path.
2. **Start slice 5 `feed-v1`** with `openspec-apply-change`; it adds
   `/api/feed` and replaces the briefing feed. It also provides `CardContext`
   for `AuthorAnswer`.
3. **Slice 6 `card-comments`**, then archive `card-generation` and
   `ingest-integrity`.
4. **Schedule a fresh items run** (`item-quality-guards` first) so the live DB
   loses its 427 duplicate pairs.

## Artifacts

- Commits: `93073ae`, `c1b5450`
- Change: `openspec/changes/card-generation/` (12/12 tasks, validates strict)
- Dogfood DB: `/tmp/opencode/lifekit-cards-dogfood.db`
- New tests: `tests/test_card_render.py`, `test_card_generation.py`,
  `test_cards_stage.py`, `test_cards_schema.py`, `test_openui_artifacts.py`

## Suggested skills

- `openspec-apply-change` — slice 5.
- `impeccable` / `frontend-design` — card library look.
- `verification-before-completion` — before marking slice 5 done.
