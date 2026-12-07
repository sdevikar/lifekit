---
branch: roadmap-v1
head: df60505dd74b25e4b6bf215fc88c40802a8c0762
base: main
pr:
status: in-progress
next: Implement item-extraction-v2 (slice 3) with human approval; run long model jobs on the home workstation.
---

# Handoff — v1 feed with comments: slices 0–2 done, 3–6 scaffolded

## Goal

Build the v1 feed-with-comments product per `docs/product/ROADMAP.md`: one
screen (the feed), cards generated from a book, comments as the only action,
coach replies. Slice 0 makes the app feed-only; slices 1–2 define card types
and the book model; slices 3–6 (extraction, card generation, feed, comments)
remain.

## Done

- `v0.1` tag on `main` (PoC with working chat and nominal feed). (`4d6bd5f`)
- Slice 0 `feed-only-ui`: removed sidebar, chat, journal, conversation routes;
  feed is the only page. (`43fee9e`)
- Slice 1 `card-types-v1`: five card types in TOML + loader. (`2edb0db`)
- Slice 2 `book-model-v1`: sections/passages/runs schema, structure stage,
  ingest/book CLI. (`da37244`)
- `feed-only-ui` proposal archived; `openspec/specs/feed-only-ui/spec.md`
  created. (`df60505`)
- Slices 3–6 scaffolded: `items`, `cards`, `comments` tables; `items` module
  skeleton; anchor helper. (`df60505`)
- Tag `v0.1` pushed; branch `roadmap-v1` pushed.

## Not done

- Slices 3 (`item-extraction-v2`), 4 (`card-generation`), 5 (`feed-v1`),
  6 (`card-comments`): proposals are drafts; no implementation beyond schema.
- LLM-dependent work (extraction windows, consolidation, usefulness judging,
  card programs, coach grounding on passages) not started.
- `item-extraction-v2` precision target (draft ≥ 0.8) undecided.

## Decisions and assumptions

| Decision | Reason |
|---|---|
| Pause after slices 0–2 | Parallel work on the home workstation; LLM busy. |
| Scaffold slices 3–6 only | Avoid half-baked LLM code; finish one slice at a time with approval. |
| Branch `roadmap-v1` for all v1 work | Keeps `main` at the PoC tag `v0.1`. |

## Open questions

- Precision target for `item-extraction-v2` (draft ≥ 0.8). Decide at pickup.
- Dogfood exit check thresholds. Decide when `card-comments` is done.
- Whether slices 3 and 4 land on `roadmap-v1` or separate branches.

## Next steps

1. Implement `item-extraction-v2` (slice 3) with human approval; run long model
   jobs on the home workstation.
2. Then slice 4 (`card-generation`), slice 5 (`feed-v1`), slice 6 (`card-comments`)
   in order.
3. Archive each proposal as its slice is implemented and tested.
4. Update `docs/arch/` and `AGENTS.md` only when a slice lands.

## Artifacts

- Roadmap: `docs/product/ROADMAP.md`
- Kanban: `docs/product/KANBAN.md`
- Proposals: `openspec/changes/{item-extraction-v2,card-generation,feed-v1,card-comments}/`
- Archived: `openspec/changes/archive/2026-11-27-feed-only-ui/`
- Commits: `43fee9e`, `2edb0db`, `da37244`, `df60505`
- Tag: `v0.1` on `main`

## Suggested skills

- `openspec-apply-change` — when implementing a slice.
- `systematic-debugging` — if parse/model errors recur.
- `verification-before-completion` — before claiming any slice done.

## How to check the state

- `git log --oneline main..roadmap-v1`
- `git status`
- `PYTHONPATH=. uv run pytest tests/ -q`
- `cd frontend && npx next build`