---
branch: roadmap-v1
head: d828627
base: main
pr:
status: in-progress
next: Start slice 5 (feed-v1); the live DB already has 133 cards
---

# Handoff — slices 0–4 done; slice 5 ready to start

## Goal

Build the v1 feed-with-comments product per `docs/product/ROADMAP.md`. Slices
0–4 are done. Slice 4 (`card-generation`) stores code-built OpenUI cards for
kept items, plus one question card per chapter. This session closes the
usefulness review, fixes the ingest-integrity gaps, and prepares the live DB for
slice 5.

## Done

- **Slice 4 implemented** (`93073ae`, `c1b5450`): `lifekit/cards/{render,
  generate,prompts,stage}.py`, the guarded `cards` migration, the card library
  and shared components, `npm run gen:openui`, and
  `lifekit ingest --book <id> --from cards` with `--force`. See the commit for
  the detail; tests are 159 pass, 1 known fail (`test_split_dyl_pdf`).
- **KANBAN phone-access row fixed** (`673ba0a`): it told the reader to copy
  `dogfood/lifekit.db` over the live DB, which would restore PoC data.
- **Live DB now holds the cards run**: `~/.lifekit/lifekit.db` = 18 sections,
  196 passages, 3,852 items (547 kept), **133 cards** (habit 5, insight 60,
  practice 54, question 13, reflect 1), 0 retired, new triggers, integrity ok.
  The run came from `/tmp/opencode/lifekit-cards-dogfood.db`; it was moved here
  (same items as the previous live DB) so slice 5 has data without another
  model run.
- **Backups**: `~/.lifekit/backups/lifekit-items-20261206.db` (live DB without
  cards) and `~/.lifekit/backups/lifekit-poc-20261129.db` (PoC DB).
- **Committed and pushed** on `roadmap-v1`: `b894d17`, `e88b2dd`, `166f5e4`,
  `baef1d7`, `1e8ac21`, `673ba0a`, `93073ae`, `c1b5450`, `d828627`.

## Slice-5 readiness (feed-v1)

Checked on 2026-12-06:

| Check | Result |
|-------|--------|
| `openspec validate feed-v1 --strict` | Valid; all planning artifacts complete |
| Data | Live DB has 133 cards with every D6 column; 547 kept items |
| Missing backend | `lifekit/serve/feed.py`, `card_state`, `card_events` |
| Missing frontend | `useFeed.ts`, `FeedCardView.tsx`, `ReactionBar.tsx` |
| To delete | briefing routes/helpers, `useBriefing.ts`, `ExerciseCard`, `ResurfacedIdeaCard`, `FadingIdeasCard`, `TodayHeader` |
| Card renderer | `cardLibrary.tsx` and `openuiShared.tsx` exist; `CardContext` is provided by this slice |
| Tests | 159 pass, 1 known fail |
| Old feed page | Currently crashes on the v1 DB because the briefing returns null exercise/idea; slice 5 replaces it |

## Not done

- **Slice 5 `feed-v1`**: `/api/feed`, reactions, the feed page, and removal of
  the briefing path.
- **Slice 6 `card-comments`**.
- **Archive `ingest-integrity` and `card-generation`** after merge.
- **Fresh items run** (`item-quality-guards` first); the live DB still has the
  427 duplicate pairs from the pre-fix items run.
- **Human visual check of the card library** — only possible once slice 5
  renders it.
- **Not committed on purpose**: `dogfood/lifekit.db` (tracked binary data),
  `.opencode/skills/impeccable` (20 MB with a platform binary),
  `.opencode/commands/impeccable.md`, `.opencode/hooks/hooks.yaml` (stale
  Serena hooks).

## Decisions and assumptions

| Decision | Reason |
|----------|--------|
| Install the cards run as the live DB | Same items as the reviewed DB, plus 133 cards; avoids a second long model run and gives slice 5 data. The previous DB is backed up. |
| Keep `673ba0a` under the slice-4 commits | It fixes a doc that would have destroyed the v1 DB. |
| Old briefing page is not patched | Slice 5 deletes it; patching dead code adds a second path. |
| Live DB keeps pre-fix duplicate items | A fresh items run is pending; the cards stage already reports the 427 collisions. |

## Open questions

1. Deck membership criteria — the `card-deck-aggregation` open questions.
2. Archive `ingest-integrity` and `card-generation` now, or after slice 5?
3. Fresh items run timing: before or after slice 5? Cards already exist for
   development; the final feed content needs the fixed items.

## Next steps

1. **Start slice 5 `feed-v1`** with `openspec-apply-change`: tables, `feed.py`,
   routes, then the feed page and reaction bar; delete the briefing path.
2. **Human-check** the feed on the live DB (phone width and desktop), including
   start-where-you-left-off, dislike/undo, and the empty state.
3. **Slice 6 `card-comments`**.
4. **Archive** `ingest-integrity` and `card-generation`; then schedule the fresh
   items run after `item-quality-guards`.
5. **Then** the polish changes: deck aggregation decision, deck UI.

## Artifacts

- Commits: `b894d17`, `e88b2dd`, `166f5e4`, `baef1d7`, `1e8ac21`, `673ba0a`,
  `93073ae`, `c1b5450`, `d828627`
- Change: `openspec/changes/card-generation/` (complete, pending archive)
- Next: `openspec/changes/feed-v1/`
- Drafts: `openspec/changes/item-quality-guards/`,
  `openspec/changes/card-deck-ui/`, `openspec/changes/card-deck-aggregation/`
- Eval: `evals/usefulness/dyl/labels.jsonl`, `evals/usefulness/dyl/report.md`
- Live DB: `~/.lifekit/lifekit.db` (133 cards); backups
  `~/.lifekit/backups/lifekit-items-20261206.db`,
  `~/.lifekit/backups/lifekit-poc-20261129.db`

## Suggested skills

- `openspec-apply-change` — slice 5.
- `test-driven-development` — feed queries and reaction state.
- `impeccable` / `frontend-design` — the feed page and card library look.
- `verification-before-completion` — before marking slice 5 done.
- `ponytail` — delete the briefing path; no fallback.

## How to check the state

- `git log --oneline main..roadmap-v1`
- `git status` (expect `dogfood/lifekit.db` modified; impeccable bundle and
  Serena hooks untracked)
- `PYTHONPATH=. uv run pytest tests/ -q` (expect 159 pass, 1 known fail
  `test_split_dyl_pdf`)
- `uv run python -c "import sqlite3; print(sqlite3.connect('$HOME/.lifekit/lifekit.db').execute('SELECT type,COUNT(*) FROM cards GROUP BY type').fetchall())"`
- `openspec status --change feed-v1` (planning complete)
- `openspec list` (three drafts plus slice 5–6)
