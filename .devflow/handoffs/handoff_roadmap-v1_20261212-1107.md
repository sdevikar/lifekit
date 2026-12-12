---
branch: roadmap-v1
head: 424d89c1380d9ddcddc44672362c5caa41417fa9
base: main
pr:
status: in-progress
next: Human-check the feed on :3783 (task 2.3), then push 424d89c
---

# Handoff — slice 5 (feed-v1) implemented; human check and push remain

## Goal

Build the v1 feed-with-comments product per `docs/product/ROADMAP.md`. Slices
0–4 are done. This session implemented slice 5 `feed-v1`: the card feed, the
reaction route, and the removal of the daily briefing. Slice 6
`card-comments` comes next.

## Done

- **Slice 5 implemented in one commit** (`424d89c`): `card_state` and
  `card_events` in `lifekit/db/schema.py`; `lifekit/serve/feed.py`
  (`default_book`, `feed_page`, `set_reaction`); `GET /api/feed` and
  `PUT /api/cards/<id>/reaction` in `lifekit/serve/server.py`; no default book;
  briefing routes and helpers deleted.
- **Frontend**: `useFeed.ts`, `FeedCardView.tsx`, `ReactionBar.tsx`, and
  `feed/page.tsx`; one column, header count, start at the furthest response,
  20-card pages, "Show earlier cards" with a scroll anchor, disliked one-line
  undo, `CardContext` + OpenUI `Renderer`. `ExerciseCard`, `ResurfacedIdeaCard`,
  `FadingIdeasCard`, `TodayHeader`, and `useBriefing` deleted.
- **Docs**: `docs/arch/README.md` (feed flow, D4 diagram, endpoint table,
  parked pillars), `AGENTS.md` (endpoints, no default book),
  `docs/arch/testing.md` (171 tests, new `test_card_feed` row).
- **Tests**: `tests/test_card_feed.py` (15) and a rewritten
  `tests/test_feed_api.py` (14) replace the briefing tests. Last local run:
  170 passed, 1 known fail (`test_split_dyl_pdf`). The human reports all tests
  pass as well.
- **Machine checks**: `npx next build` and `npx eslint src` clean;
  `/api/feed` on the live DB returns 133 cards, 20 per page, `next_cursor` 20;
  like → undo round trip; old routes 404; `init_db` twice on a fresh DB and a
  dogfood copy, integrity ok.
- **Running app for the check**: `lifekit ui` on `127.0.0.1:3783` (live DB,
  133 cards), API on `:8765`. The day-old `deploy_local.sh` stack (web `:3000`)
  was stopped first because it held `:8765` and served a pre-slice-5 build.

## Not done

- **Task 2.3, the human visual check** (the only unchecked box): start point,
  dislike/undo, header count, "Show earlier cards" scroll steadiness, phone
  width over Tailscale, empty state.
- **Push**: `424d89c` is committed on `roadmap-v1`, not pushed. The remote is
  still at `b703e90`.
- **Ponytail-review findings from `424d89c`** (reported, not applied):
  1. A failed reaction sets `error` but the error box only renders when the feed
     is empty, so it reverts silently (`useFeed.ts` `react`, `page.tsx`).
  2. `_book_info` has no caller (`server.py`); the design says keep it for
     slice 6.
  3. `py-3` on the disliked row is overridden by `.lk-card`'s 20px padding.
  4. The 400 for a non-numeric `after`/`before` cursor has no test.
- **`lifekit ui` supervisor bug found, not fixed** (`lifekit/ui/serve.py`): if
  another process already holds `:8765` when it starts, the spawned API dies,
  the supervisor sees the port up, keeps the dead child, and prints
  "Feed API exited — restarting" every 2s while an orphan serves the port.
  Deserves its own small commit (make `_wait_for_port_with_proc` check the
  child it just spawned, or surface stderr instead of `DEVNULL`).
- **KANBAN row for slice 5** still says "slice 5 replaces the briefing"; move
  it to Done after the merge.
- **Archive** `ingest-integrity` and `card-generation` after merge.
- **Fresh items run** (`item-quality-guards` first); the live DB still has the
  427 duplicate pairs from the pre-fix items run.
- **Not committed on purpose**: `dogfood/lifekit.db` (tracked binary data),
  `.opencode/skills/impeccable`, `.opencode/commands/impeccable.md`,
  `.opencode/hooks/` (stale Serena hooks).

## Decisions and assumptions

| Decision | Reason |
|----------|--------|
| One commit for the whole slice | The change's migration plan says tables, endpoints, page, and removals land together; a half-applied slice leaves the old page crashing on the v1 DB. |
| State in `card_state`/`card_events`, no FK | The cards stage rewrites `cards`; a pipeline run must never touch user state, and a retired card can return with the same id. |
| Cursors by existence checks, not the design's 21st row | Same behavior with fewer moving parts: one indexed `SELECT 1` per cursor. Tests pin the required outcomes. |
| No default book | ROADMAP D1 / change spec: with no `book_id`, use the book whose cards changed most recently. |
| `_book_info` kept though unused | The approved design (D5) says keep it for slice 6. |
| No frontend test for the feed | The project has no frontend test harness since slice 0 removed the conversation test; build + eslint + human check are the stated verification (task 2.1). |
| `deploy_local.sh` stopped and `lifekit ui` started | `deploy_local.sh` held `:8765` with a stale build; the check needs the live DB with 133 cards. |
| Push held until the human check | Task 2.3 is an explicit human gate; keep the remote green until it passes. |

## Open questions

1. Deck membership criteria — the `card-deck-aggregation` open questions. Not
   needed for slice 5.
2. Archive `ingest-integrity` and `card-generation` now, or after slice 5's
   push? Same answer as last session's question, still open.
3. Fresh items run timing: before or after slice 6? Cards exist for
   development; final feed content needs the fixed items.
4. Fix the `lifekit ui` supervisor now or leave it until it bites again? It is
   a real fork loop when a port is busy.
5. Show an inline error when a reaction or a page load fails, or keep the quiet
   revert? Ponytail finding 1.

## Next steps

1. **Human-check the feed** on `http://127.0.0.1:3783/feed` (phone via the
   workstation tailnet IP on `:3783`): start point, dislike/undo, header count,
   "Show earlier cards", phone width, empty state on a throwaway DB.
2. **Apply any visual fixes**, then re-run `npx next build` and the suite.
3. **Push** `roadmap-v1` and verify the remote tree (`git ls-remote`, or
   `git log origin/roadmap-v1 -1` after the push).
4. **Optional**: apply ponytail findings 1–4, and fix the `lifekit ui`
   supervisor bug, as separate commits.
5. **Slice 6 `card-comments`** with `openspec-apply-change`.
6. **Archive** `ingest-integrity` and `card-generation`; then schedule the fresh
   items run after `item-quality-guards`.
7. **Then** the polish changes: deck aggregation decision, deck UI.

## Artifacts

- Commit: `424d89c`
- Change: `openspec/changes/feed-v1/` (7/8 tasks; task 2.3 open)
- Backend: `lifekit/serve/feed.py`, `lifekit/serve/server.py`,
  `lifekit/db/schema.py`
- Frontend: `frontend/src/app/feed/page.tsx`,
  `frontend/src/components/feed/FeedCardView.tsx`,
  `frontend/src/components/feed/ReactionBar.tsx`,
  `frontend/src/hooks/useFeed.ts`
- Tests: `tests/test_card_feed.py`, `tests/test_feed_api.py`
- Docs: `docs/arch/README.md` → "Data flow: the feed", "D3: Feed (slice 5)"
- Live DB: `~/.lifekit/lifekit.db` (133 cards); backups
  `~/.lifekit/backups/lifekit-items-20261206.db`,
  `~/.lifekit/backups/lifekit-poc-20261129.db`
- Previous handoff: `.devflow/handoffs/handoff_roadmap-v1_20261206-2218.md`

## Suggested skills

- `verification-before-completion` — before the push.
- `ponytail-review` — after any follow-up fix commit.
- `impeccable` / `frontend-design` — only if the visual check asks for UI
  changes; `DESIGN.md` is the source of truth.
- `openspec-apply-change` — slice 6.
- `ponytail` — delete the briefing leftovers; no fallback.

## How to check the state

- `git log --oneline main..roadmap-v1` (tip `424d89c`, unpushed)
- `git status` (expect `dogfood/lifekit.db` modified; impeccable bundle and
  Serena hooks untracked)
- `PYTHONPATH=. uv run pytest tests/ -q` (expect 170 pass, 1 known fail
  `test_split_dyl_pdf`)
- `uv run python -c "import sqlite3; print(sqlite3.connect('$HOME/.lifekit/lifekit.db').execute('SELECT type,COUNT(*) FROM cards GROUP BY type').fetchall())"`
- `curl -s http://127.0.0.1:8765/api/feed | head -c 200`
- `ss -ltn | grep -E ':3783|:8765'` (both should listen)
- `openspec status --change feed-v1` (planning complete; 7/8 tasks)
- `openspec list` (three drafts plus slice 6)
