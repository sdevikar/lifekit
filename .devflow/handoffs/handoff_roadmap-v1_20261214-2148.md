---
branch: roadmap-v1
head: 2494da257552c9e623aaf586df7739f9622a1c12
base: main
pr:
status: in-progress
next: Approve the `.agents/intent.md` stage-table diff, then build the three v1 polish changes.
---

## Goal

Close v1: keep the feed/comment/coach slice honest about being code-complete
rather than done, and capture the human's post-dogfood wishlist as approved-in-
principle phases without losing any item. The branch also carries the v1 slices
0–6, which are still unmerged.

## Done

- Slices 0–6 are code-complete on `roadmap-v1`; the feed, comments, coach
  replies, reactions, and the Lemonade provider all work. The human verified
  on 2026-12-14 that a comment gets a coach reply, so the live-model reply path
  is proven (the previous handoff's main unproven item).
- `150136f` — earlier docs commit marked v1 done and moved the board to
  dogfood. Its "done" wording was later softened to "code-complete".
- `e7af0ed` — session artifacts: the previous handoff, the impeccable skill and
  command, hooks, and an updated `dogfood/lifekit.db`.
- `2494da2` — ROADMAP, KANBAN, and README now say v1 is **code-complete** with
  v1 polish before done; a phase map buckets the nine wishlist items into
  v1/v2/v3/v4/v5; nine draft proposals exist, one per item, and all pass
  `openspec validate`.
- Pushed `roadmap-v1` to `origin/roadmap-v1`; remote head equals local `2494da2`.

## Not done

- No v1 polish code yet. The three drafts are unbuilt: `coach-typing-indicator`,
  `reaction-set`, `comment-author-labels`.
- Three browser checks are still unticked: `feed-v1` 2.3, `card-comments` 2.2
  and 2.4. The coach-reply part of 2.4 is now confirmed; the rest (question card
  reveal, Retry with Ollama stopped, markdown, phone view) is not.
- `.agents/intent.md` still lists only stages 0–v4 and the old v2–v4 one-liners.
  The exact diff is in Open questions; it needs explicit approval.
- Dogfood exit thresholds are still the draft in ROADMAP; the dislike measures
  need restating for the reaction set.
- `conversations.card_id` in `~/.lifekit/lifekit.db` is still unconfirmed (the
  prior handoff found it absent until `init_db()` ran on a copy).
- No PR for `roadmap-v1` → `main`; `feed-v1`, `card-comments`, `card-type-icons`,
  and `lemonade-provider` remain unarchived.

## Decisions and assumptions

| Decision | Reason |
|---|---|
| v1 is code-complete, not done | The human's 2026-12-14 wishlist names polish (items 1, 2, 5) before v1 counts as feature-complete |
| Bucket: 1, 2, 5 → v1; 3, 7 → v2; 4, 6 → v3; 8 → v4; 9 → v5 | Small visible polish first; interaction changes next; content/voice and phone-native work later |
| Split wishlist item 8: natural reply pause → v4 with notifications | Both are "presence outside the open thread"; the pause pairs with the typing indicator |
| Nine separate draft proposals rather than one umbrella | OpenSpec is one slice per change; an umbrella would not be buildable or verifiable |
| Every proposal says "Draft, not approved" | The human approves; agents never self-approve |
| Did not edit `.agents/intent.md` | That file changes only with explicit approval; the diff is proposed below |
| Committed the handoff, skill, and dogfood DB with the session artifacts | User asked to commit the uncommitted changes; handoffs are tracked in this repo (`.devflow/.gitignore` whitelists `handoffs/`) |
| Left the three browser checks unticked | "I checked" confirmed comments and the coach reply; it did not confirm the other UI paths, and ticking unverified UI would be false |

## Open questions

- Approve the `.agents/intent.md` stage-table change? Proposed replacement for
  lines 97–100:
  `| 2. v2 | A "+" button, a worksheet card type, coach replies to reactions, and a comment panel that opens over the card. |`
  `| 3. v3 | A user profile, a chosen coach voice (or the author's tone), richer card layouts, and media in cards. |`
  `| 4. v4 | Share a card and its context to an external chat app, plus a natural reply pause and notifications to the card. |`
  `| 5. v5 | A native Android app, and the project rename. |`
  The v1 row stays **Current** until polish lands.
- Confirm the reaction set before building `reaction-set`. Proposed: like, love,
  surprise, think, sad, dislike. Also confirm how the dogfood "at most 20%
  disliked" measures read once dislike is one of six reactions.
- The user label: the proposal says "You"; the wishlist said "user". Which
  wording should the thread show?
- Does `lifekit ui` migrate the live DB? If not, make it run `init_db()` before
  dogfood, or confirm `conversations.card_id` exists.
- Decide the dogfood exit thresholds before dogfood starts. Draft is in ROADMAP:
  feed opened 10 of 14 days, ≤20% dislike on reacted cards, ≤20% dislike on
  coach replies, ≥80% item-extraction precision.
- Does dogfood start after the three polish builds, or in parallel once the
  browser checks pass? The current docs imply polish first.

## Next steps

1. Approve or amend the `.agents/intent.md` stage-table diff above.
2. Confirm the three v1 polish drafts and the reaction set, then build them in
   this order: `comment-author-labels`, `coach-typing-indicator`,
   `reaction-set`.
3. Run the remaining browser checks (`feed-v1` 2.3; `card-comments` 2.2 and the
   rest of 2.4) and tick them.
4. Restate the dogfood dislike measures for the reaction set and freeze the
   thresholds.
5. Confirm `conversations.card_id` in `~/.lifekit/lifekit.db`, or make
   `lifekit ui` run `init_db()`.
6. Open the PR `roadmap-v1` → `main`; after merge, archive `feed-v1`,
   `card-comments`, `card-type-icons`, and `lemonade-provider`.
7. After dogfood, start v2 with `coach-answers-reactions` and
   `card-comment-overlay`; `card-deck-aggregation` and `card-deck-ui` also wait
   there.

## Artifacts

- `docs/product/ROADMAP.md` — stages, wishlist phase map, dogfood exit check.
- `docs/product/KANBAN.md` — Now, v2 drafts, deferred, open questions.
- `openspec/changes/coach-typing-indicator/`, `reaction-set/`,
  `comment-author-labels/`, `coach-answers-reactions/`, `card-comment-overlay/`,
  `user-profile-coach-voice/`, `rich-media-cards/`,
  `coach-delay-notifications/`, `android-app-rename/`.
- `.devflow/handoffs/handoff_roadmap-v1_20261214-2053.md` — the handoff this
  session picked up.
- `openspec/changes/feed-v1/`, `card-comments/`, `card-type-icons/`,
  `lemonade-provider/` — pending archive after merge.

## Suggested skills

- `openspec-apply-change` + `ponytail` — build the v1 polish drafts with the
  smallest complete change.
- `impeccable` (or `frontend-design`) — typing dots, the reaction palette, and
  the author label are UI work; read `DESIGN.md` first.
- `verification-before-completion` — before ticking checks or claiming a build
  passes.
- `atomic-commits` — one commit per polish slice.
- `systematic-debugging` — only if a test or the app fails.

## How to check the state

```bash
git log --oneline main..HEAD
git status --short
openspec list
for n in coach-typing-indicator reaction-set comment-author-labels \
  coach-answers-reactions card-comment-overlay user-profile-coach-voice \
  rich-media-cards coach-delay-notifications android-app-rename; do
  openspec validate "$n"
done
PYTHONPATH=. uv run pytest tests/ -q   # 1 known failure: test_split_dyl_pdf
cd frontend && npx next build
```
