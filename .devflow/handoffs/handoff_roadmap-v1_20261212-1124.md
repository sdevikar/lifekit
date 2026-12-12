---
branch: roadmap-v1
head: a7a8a2724a21938236fd75f8b3019ec374ad5cdd
base: main
pr:
status: in-progress
next: Implement slice 6 card-comments with openspec-apply-change
---

# Handoff — icons, ponytail fixes, and the archive are pushed; slice 6 is next

## Goal

Build the v1 feed-with-comments product per `docs/product/ROADMAP.md`. Slices
0–5 are implemented; slice 5 (`feed-v1`) is committed, unpushed. This session
added card type icons, applied the ponytail review fixes, and archived two
completed changes. Slice 6 `card-comments` is next, in a later session.

## Done

- **Slice 5** (`424d89c`): feed API, reactions, feed pages, briefing removed —
  see `.devflow/handoffs/handoff_roadmap-v1_20261212-1107.md`.
- **Card type icons, confirmed by the human on desktop** (`f7cafc5`;
  `openspec/changes/card-type-icons/`): `FeedCard` in
  `frontend/src/lib/cardLibrary.tsx` draws an inline SVG before the badge label
  — lightbulb (insight), checklist (practice), loop (habit), pen (reflect),
  question mark (question). 12px, `currentColor`, `aria-hidden`, `gap-1.5`;
  unknown type shows the label alone. Lucide path data inlined (ISC), no new
  dependency. All tasks checked.
- **OpenUI artifacts regenerated** (`npm run gen:openui`): only the
  `openui_card_schema.json` and `openui_prompt.py` source-hash lines changed.
- **Ponytail fixes 1, 3, 4 applied** (`1a4152c`; finding 2 skipped on purpose):
  - Reaction and page-load failures show an inline `role="alert"` line above
    the feed (`page.tsx`); cleared on the next successful reaction
    (`useFeed.ts`).
  - Disliked row uses `py-3!` so the compact padding actually wins over
    `.lk-card`'s unlayered 20px.
  - `tests/test_feed_api.py::test_non_numeric_cursor`, parametrized over
    `after` and `before`, pins the 400.
- **Archived** `ingest-integrity` and `card-generation`: synced three new main
  specs (`openspec/specs/ingest-integrity/`, `card-generation/`,
  `card-library/`), then moved both changes to
  `openspec/changes/archive/2026-12-12-*`. `openspec validate --specs` passes
  4/4.
- **Verification**: `npx next build` and `npx eslint src` clean;
  `PYTHONPATH=. uv run pytest tests/ -q` → 172 passed, 1 known fail
  (`test_split_dyl_pdf`). `lifekit ui` restarted on the new build; `:3783`
  and `:8765` listen and `/api/feed` returns the book.
- **Pushed**: `origin/roadmap-v1` is at `a7a8a27`, which includes `424d89c`.

## Not done

- **Phone check** of the feed: deferred by the user to a later roadmap stage.
- **Archive `card-type-icons` and `feed-v1`** after their commits/merge. Both
  are pushed; `card-type-icons` has all tasks checked.
- **KANBAN row for slice 5** still says "slice 5 replaces the briefing"; move
  it to Done.
- **Fresh items run** (`item-quality-guards` first); live DB still has the 427
  duplicate pairs from the pre-fix items run.
- **`lifekit ui` supervisor bug** (`lifekit/ui/serve.py`): a foreign process
  holding `:8765` makes the spawned API die while start-up reports success;
  the loop then restarts it every 2s. Not touched.
- **Not committed on purpose**: `dogfood/lifekit.db` (tracked binary),
  `.opencode/skills/impeccable/`, `.opencode/commands/impeccable.md`,
  `.opencode/hooks/` (stale Serena hooks).

## Decisions and assumptions

| Decision | Reason |
|----------|--------|
| Inline SVGs, no `lucide-react` | Five icons do not justify a permanent dependency; the project has no icon library. |
| Icons inherit the badge color; no per-type colors | Per-type colors need new light/dark tokens and an AA check; DESIGN.md allows icon *or* label, and the label is already there. |
| Icons `aria-hidden` | The badge label already names the type; a screen reader should not hear it twice. |
| Icon mapping lightbulb / checklist / loop / pen / question | Glyph matches what the card asks of the reader (idea, steps, repetition, writing, answer). |
| Spec delta on `card-library`, new change `card-type-icons` | The badge lives in the card library component; project rule is one change per described tweak. |
| Error line above the feed, not per-card | One failure message for load and reaction; the empty-feed block keeps its Retry. |
| `py-3!` rather than a new CSS class | Unlayered `.lk-card` padding beats layered utilities; one character fixes the intent. |
| `_book_info` kept despite having no caller | The approved feed-v1 design says keep it for slice 6. |
| Archived with sync | User approved; without sync the requirement text would exist only inside the archived change. |
| Three commits: icons, fixes, archive | Each is a separate unit of work; the icon feature carries its openspec change and regenerated hash. |
| Handoff committed after the code commits | The handoff records the final SHAs and remote state; it rides in its own docs commit. |

## Open questions

1. The icon check passed, but Reflect appears only once in the live feed; if a
   glyph proves wrong later, change `TYPE_ICONS` and the card-library spec
   together.
2. Is the inline reaction-failure message good copy, or should it say what to
   do (e.g. "Retry")?
3. Fix the `lifekit ui` supervisor bug this cycle or leave it until it bites
   again?
4. Archive `feed-v1` and `card-type-icons` right after their commits, or wait
   for a merge?
5. Deck membership criteria — still open from `card-deck-aggregation`.
6. Fresh items run timing: before or after slice 6?

## Next steps

1. **Slice 6 `card-comments`** with `openspec-apply-change`.
2. **Archive** `feed-v1` and `card-type-icons` (both pushed, tasks complete).
3. **KANBAN**: move the slice 5 row to Done.
4. **Optional**: fix the `lifekit ui` supervisor bug as its own commit.
5. **Fresh items run** after `item-quality-guards` (archived; the guards are
   in the pipeline now).
6. **Then** the polish work: deck aggregation decision, deck UI.

## Artifacts

- Commits: `f7cafc5` (icons), `1a4152c` (feed fixes), `a7a8a27` (archive),
  `424d89c` (slice 5); all pushed
- Change: `openspec/changes/card-type-icons/` (all tasks done)
- Change: `openspec/changes/feed-v1/` (7/8; task 2.3 desktop done, phone deferred)
- Frontend: `frontend/src/lib/cardLibrary.tsx` (`TYPE_ICONS`, `TypeIcon`),
  `frontend/src/app/feed/page.tsx`,
  `frontend/src/hooks/useFeed.ts`,
  `frontend/src/components/feed/FeedCardView.tsx`
- Tests: `tests/test_feed_api.py`, `tests/test_card_feed.py`
- Specs: `openspec/specs/{ingest-integrity,card-generation,card-library}/`
- Archive: `openspec/changes/archive/2026-12-12-{ingest-integrity,card-generation}/`
- Live DB: `~/.lifekit/lifekit.db` (133 cards; insight 60, practice 54,
  question 13, habit 5, reflect 1)
- App log: `/tmp/lifekit-ui.log`
- Previous handoff: `.devflow/handoffs/handoff_roadmap-v1_20261212-1107.md`

## Suggested skills

- `verification-before-completion` — before each commit and the push.
- `ponytail-review` — after the commit that carries the fixes.
- `impeccable` / `frontend-design` — only if the icon check asks for changes.
- `openspec-apply-change` — slice 6.
- `openspec-archive-change` — after slice 6, for `feed-v1` and
  `card-type-icons`.

## How to check the state

- `git log --oneline origin/roadmap-v1 -4` (tip `a7a8a27`; local adds the
  handoff commit on top)
- `git status` (expect `dogfood/lifekit.db` modified and the untracked
  `.opencode/` items)
- `PYTHONPATH=. uv run pytest tests/ -q` (expect 172 pass, 1 known fail)
- `curl -s http://127.0.0.1:8765/api/feed | head -c 120`
- `ss -ltn | grep -E ':3783|:8765'` (both should listen)
- `openspec list` (feed-v1, card-type-icons, plus the draft changes)
- `openspec validate --specs` (4/4)
