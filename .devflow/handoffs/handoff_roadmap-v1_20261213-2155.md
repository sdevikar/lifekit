---
branch: roadmap-v1
head: ac94297f1764a782d52484cd910f4a86ee536d0b
base: main
pr:
status: in-progress
session: ses_d8f003b17ffe20r67B2I2BIfHJ
summary: Slice 6 card-comments is implemented, tested and pushed; only the live-model coach reply and the remaining visual checks are unproven.
next: Restart `lifekit ui`, open the feed, and finish the visual check for 2.2/2.4.
---

## Goal

Give every feed card a comment thread with a coach reply grounded in that card's
own book (ROADMAP v1, slice 6 `card-comments`).

## State

- A comment posts, is stored before the model call, and appears in the card's thread.
- A failed coach reply keeps the comment and offers Retry (seen in the browser).
- The feed entry now carries `comment_count`, `answered`, and the last 2 messages.

## Decisions

| Decision | Reason |
|---|---|
| Ground the coach on the card's book via `passages` neighbors (`n ± 1`) and top-3 `passages_fts` hits, capped at 6,000 chars | Slice 6's whole point; the old chat grounding was per-book and is gone |
| Store the comment first, stream the reply, and keep the comment on failure | The user's words are never lost (spec requirement) |
| React only to coach messages; `messages.reaction` allows `like`/`dislike`/`NULL` | Matches the feed's card-reaction rule; 400 on a user comment |
| Render a reply through the OpenUI `Renderer` when it starts with `root`, otherwise markdown | A malformed UI spec shows as readable text instead of a blank card |
| Remove `python -m lifekit.store`; `make ingest` now calls `lifekit ingest` | One ingest path (no fallback scope creep) |

## Dead ends

- Earlier `lifekit ui` / `deploy_local.sh` processes kept serving the old feed shape
  (no `comment_count`) and the old frontend build. Restart the stack before any
  browser check; `curl :8765/api/feed` shows which shape is live.
- The empty `ORDER BY` in `_comment_meta` needed `ORDER BY conv.card_id, m.id` so
  the last-2 window comes out oldest-first; do not re-add a `reverse()`.
- Local Ollama's model store is empty and gufo on `:8081` is not listening, so every
  reply fails here. Do not read that as a code bug.

## Open questions

- Which backend should serve coach replies: home Ollama over Tailscale
  (`OLLAMA_BASE_URL` + a model that exists there) or gufo on `:8081`? `~/.lifekit/config.json`
  still names `gemma4:e4b`, which no reachable store has.
- Tasks 2.2 and 2.4 are still unchecked: the question-card reveal, habit check-in,
  "View all N comments", markdown in a comment, and the phone layout were not verified.

## Next steps

1. Restart `lifekit ui`, then finish the visual check above and tick 2.2/2.4.
2. Set a reachable model, post one comment, and confirm a real streamed reply plus
   Retry after stopping the model.
3. Commit this handoff (`docs` commit, or fold into the next one).
4. After merge: move the slice-6 KANBAN row to Done and archive the OpenSpec change.

## Artifacts

- `openspec/changes/card-comments/` — proposal, design (D1–D7), spec, tasks.
- `docs/arch/README.md` (comment flow, routes, D4 section), `docs/arch/testing.md`.
- `.devflow/handoffs/handoff_roadmap-v1_20261212-1124.md` — the handoff this session picked up.
- Untracked on purpose: `.opencode/` (impeccable skill, commands, hooks) and `dogfood/lifekit.db`.
