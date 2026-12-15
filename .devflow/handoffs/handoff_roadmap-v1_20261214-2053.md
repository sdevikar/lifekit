---
branch: roadmap-v1
head: 150136f871e3c749dece67b7517a1c99c4df40e4
base: main
pr:
status: in-progress
session: ses_d8d3feee0ffeD1SieKyItnFYhq
summary: v1 is recorded as done in the product docs and the board now points at dogfood; three browser checks and the PR remain.
next: Approve or reject the one-line `.agents/intent.md` change that records v1 as done.
---

## Goal

Close out v1 after slice 6: record the stage as done in the product docs and
point the project at the dogfood phase.

## State

- v1 reads as done in ROADMAP, KANBAN, README, and AGENTS; dogfood is next.
- Slices 5 and 6 are in the board's Done table, each naming its open browser check.
- The docs record the suite at 196 tests with the one known failure.

## Decisions

| Decision | Reason |
|---|---|
| Left the three browser checks unticked and named them in the docs | "Done" here means code-complete; ticking unverified UI would be false |
| Kept `main` as base; left the two OpenSpec changes unarchived | Both changes say archive after merge |
| Did not touch `.agents/intent.md` | That file changes only with explicit approval; the diff is in Open questions |
| Docs-only commit, no code change | The slices already shipped; only their recorded status was stale |

## Dead ends

None this session.

## Open questions

- Approve the exact `.agents/intent.md` change? Line 99 becomes
  `| 1. v1 | One book as a feed of cards, with comments, coach replies, and reactions. Done 2026-12-14. |`
- Decide the dogfood exit check before dogfood starts. Draft thresholds: feed
  opened 10 of 14 days, at most 20% of reacted cards disliked, at most 20% of
  coach replies disliked, at least 80% item-extraction precision.
- Does `lifekit ui` migrate the live DB? The prior handoff found no
  `conversations.card_id` until `init_db()` ran on a copy. Not investigated.

## Next steps

1. Approve or reject the `.agents/intent.md` line above.
2. Run the three browser checks (`feed-v1` 2.3; `card-comments` 2.2 and 2.4) and tick them.
3. Decide the dogfood exit check thresholds.
4. Confirm `conversations.card_id` exists in `~/.lifekit/lifekit.db`, or make `lifekit ui` run `init_db()`.
5. Open the PR `roadmap-v1` → `main`; after merge, archive `feed-v1`,
   `card-comments`, `card-type-icons`, and `lemonade-provider`.

## Artifacts

- `docs/product/KANBAN.md` — Now section lists the open checks and archive list.
- `.devflow/handoffs/handoff_roadmap-v1_20261213-2310.md` — the handoff this session picked up.
- `openspec/changes/feed-v1/`, `card-comments/`, `lemonade-provider/` — pending archive.
