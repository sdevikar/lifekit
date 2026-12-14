---
branch: roadmap-v1
head: ccb1b57
base: main
pr:
status: in-progress
next: Restart `lifekit ui`, post a comment on a card, and finish the visual checks for tasks 2.2 and 2.4.
---

## Goal

Slice 6 (`card-comments`) is complete in code but its one unproven behavior was
a real coach reply: the machine had no reachable model. This session moved the
app onto the local Lemonade server and pointed the coach at
`Ornith-1.5-9B-Loom`, then proved one reply end to end.

## Done

- `ccb1b57` — `lemonade` is a provider. Endpoint `http://127.0.0.1:13305/api/v1`
  (`LEMONADE_BASE_URL` overrides it), default model `Ornith-1.5-9B-Loom`, no API
  key. `openrouter_provider.py` gained a `base_url` parameter and
  `lemonade_provider.py` reuses that transport.
- Runtime switched: `~/.lifekit/config.json` is
  `{"provider": "lemonade", "model": "Ornith-1.5-9B-Loom"}`.
- One real reply streamed in 10.6 s, 883 chars, grounded on the card's book and
  quoting it, on a copy of the live DB (card "Reframing as a core designer
  mindset"). The feed was not restarted for that check.
- `uv run pytest tests/ -q` → 195 passed, 1 failed (`test_split_dyl_pdf`, the
  known hardcoded-path failure). `make lint` clean.
- OpenSpec change `openspec/changes/lemonade-provider/` (proposal, delta spec,
  tasks) — all tasks ticked.
- `AGENTS.md` provider row and `.env.example` (`LEMONADE_BASE_URL`).

## Not done

- Browser check for tasks 2.2 and 2.4 of `card-comments`: question-card reveal,
  habit check-in, "View all N comments", markdown in a comment, phone layout,
  and Retry after stopping Lemonade.
- `plan_forge` (`forge_plan.py`) and the validate judge still call `ollama`
  directly. Deliberate: they were deferred by the original `llm-provider-config`
  change and are dev tools, not the app.
- No PR is open for `roadmap-v1`; nothing was merged to `main`.
- After merge: move the slice-6 KANBAN row to Done and archive
  `openspec/changes/card-comments/` and `openspec/changes/lemonade-provider/`.

## Decisions and assumptions

| Decision | Reason |
|---|---|
| Reuse the OpenRouter transport with a `base_url` parameter instead of a second urllib client | Lemonade serves the same OpenAI chat-completions shape; a copy would be 80 duplicated lines |
| No API key for Lemonade | The server ignores the bearer token; `OPENROUTER_API_KEY` stays the only key the app knows |
| Default model `Ornith-1.5-9B-Loom`, base URL `:13305` | Matches the OpenCode settings on this machine and the model that is downloaded there (262k context, 4k output) |
| Keep `ollama` as the default provider; switch only `~/.lifekit/config.json` | The repo default stays portable; the machine's runtime switch lives in the user's config |
| Drop `reasoning_content` deltas | The model streams its thinking before the answer; the coach must only receive `content` |

## Open questions

- Does the coach output fit `Ornith`'s 4,096-token output cap for long,
  quote-heavy cards? The one observed reply was 883 characters, well under it;
  no cap was hit in this session.
- Should `lifekit ui` also call `init_db()`? The live DB had no
  `conversations.card_id` until `init_db()` ran on a copy, so a stale DB will
  break comments until the schema is migrated. Not investigated.

## Next steps

1. Restart `lifekit ui`, post a comment on a card, and finish the visual checks
   for `card-comments` tasks 2.2 and 2.4 (question reveal, habit check-in, "View
   all N comments", markdown, phone layout, Retry with Lemonade stopped).
2. Confirm the stale-DB question above: run `lifekit ui` against the current
   `~/.lifekit/lifekit.db` and check that `conversations.card_id` exists.
3. Open a PR for `roadmap-v1` → `main`.
4. After merge: move the slice-6 KANBAN row to Done and archive the two OpenSpec
   changes.

## Artifacts

- `ccb1b57` — the Lemonade provider commit.
- `openspec/changes/lemonade-provider/` — proposal, delta spec, tasks.
- `openspec/changes/card-comments/` — slice 6 (`tasks.md` 2.2/2.4 still open).
- `lifekit/llm/lemonade_provider.py`, `lifekit/llm/config.py`.
- `.devflow/handoffs/handoff_roadmap-v1_20261213-2155.md` — the handoff this
  session picked up.

## Suggested skills

- `impeccable` — when reviewing the feed/comment UI in the browser.
- `systematic-debugging` — if the stale-DB question turns into a real failure.
- `verification-before-completion` — before calling the slice-6 visual checks done.

## How to check the state

```bash
git log --oneline main..HEAD
git status --short          # dogfood/lifekit.db is dirty on purpose
python -m lifekit.config view
uv run pytest tests/ -q     # 195 passed, 1 known failure
```
