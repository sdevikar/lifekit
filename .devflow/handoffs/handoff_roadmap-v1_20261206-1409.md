---
branch: roadmap-v1
head: baef1d73a1576731b0aace4cd17588262eabf248
base: main
pr:
status: in-progress
next: Start slice 4 card-generation; the three polish proposals wait for approval
---

# Handoff — ingest-integrity shipped, eval closed, polish proposals drafted

## Goal

Build the v1 feed-with-comments product per `docs/product/ROADMAP.md`. Slices
0–3 are done. This session reviewed and shipped `ingest-integrity`, closed the
slice-3 usefulness review, moved the reviewed items database to the live path,
and drafted three polish changes for later. Slices 4–6 remain.

## Done

- **Shipped `ingest-integrity`** in `b894d17` (reviewed, one docs gap fixed):
  FTS delete/update triggers, `--replace` re-ingest guard, `BEFORE INSERT`
  section guards, foreign keys in the items stage, docs and 6 tests.
- **Closed the usefulness review** (human verdict, 2026-12-06): 28 sampled
  items, 27 useful. Precision 0.92 on the 13 judge-kept items; the generated
  report still says `FAIL` only because it needs 30 labels. Labels and report
  are committed under `evals/usefulness/dyl/`.
- **Moved the reviewed database to the live path**: `~/.lifekit/lifekit.db`
  (18 sections, 196 passages, 3,852 items / 547 kept, 0 orphans, new triggers
  applied). The old PoC DB is backed up at
  `~/.lifekit/backups/lifekit-poc-20261129.db`. `/tmp/opencode/test3.db` is
  gone (moved).
- **Drafted three changes** (validate strict, unapproved):
  - `item-quality-guards` — deterministic dedupe (exact + near-duplicate),
    clear-content guard, labeler shows the fields the card shows.
  - `card-deck-ui` — stacked cards, flip through, last card asks for the
    response, one reaction and one thread per stack.
  - `card-deck-aggregation` — decision-only change for deck membership
    (`skip_specs: true`).
- **Committed and pushed** on `roadmap-v1`:
  - `b894d17` Ingest integrity.
  - `e88b2dd` Docs: close the usefulness review; add the three proposals.
  - `166f5e4` Config: drop Serena/rea MCP, add LSP servers, ER diagram.
  - `baef1d7` OpenCode: design/motion/Swift skills.
  - Handoff commit follows this file.

## Not done

- **Approve or amend the three proposals** — they are drafts; the human
  approves, the agent does not.
- **Archive `ingest-integrity`** — complete and validates strict; not archived.
- **Slices 4–6**: `card-generation`, `feed-v1`, `card-comments`.
- **Fresh items run** — the live DB predates the dedupe and prompt fixes, so it
  still contains 103 duplicate `item_key`s and the old model output.
- **Not committed on purpose** (say so if the user wants them):
  `dogfood/lifekit.db` (tracked binary data, `*.db` is ignored),
  `.opencode/skills/impeccable` (20 MB, includes a platform binary),
  `.opencode/commands/impeccable.md` (needs that skill),
  `.opencode/hooks/hooks.yaml` (stale Serena hooks).

## Decisions and assumptions

| Decision | Reason |
|----------|--------|
| Close the eval by human review, not by the report | Precision 0.92 is above the 0.8 target; the report's FAIL is only the 30-label minimum. Two more labels would flip it to PASS. |
| Record the exact numbers instead of editing the report | The report is generated; KANBAN states the human verdict and the report's real output. |
| The `None` practice card was a labeler bug, not a card bug | The item stores a real purpose and four steps; the labeler only prints `summary` (insight-only). The card would render the content. `item-quality-guards` fixes the labeler and still guards empty content. |
| Move `test3.db` to `~/.lifekit/lifekit.db` | `/tmp` is ephemeral; this is the reviewed v1 run and the path the app reads. The old PoC DB is backed up, not deleted. |
| Commit the proposals before approval | The user asked to commit everything; mark them as drafts in KANBAN and do not implement before approval. |
| Exclude the 20 MB impeccable bundle and the stale Serena hooks | A vendored binary and dead hooks do not belong in git; both stay usable locally. |
| Deck aggregation is a decision-only change | The user does not know the criteria yet; guessing in card generation would lock in an unapproved rule. |

## Open questions

1. **Deck membership** — one item split into several cards, or several related
   items grouped? Does a deck mix card types? What is the min/max size? These
   are the `card-deck-aggregation` open questions and must be answered by the
   human.
2. **Gate source for the future** — the next items run should use the aligned
   prompt and the new quality guards; decide whether to re-label from that run.
3. **Archive timing** — archive `ingest-integrity` now, or batch it with the
   next archive.

## Next steps

1. **Start slice 4 `card-generation`** — cards table, code-built OpenUI,
   `SourceLabel` from book title + chapter; extend the `--replace` guard to
   cards in the same change.
2. **Approve, amend, or reject** the three draft proposals; `item-quality-guards`
   should land before the next long items run.
3. **Archive `ingest-integrity`** (`openspec-archive-change`; it adds a new
   capability, so sync the spec).
4. **Slices 5 and 6** — `feed-v1`, then `card-comments`.
5. **Then the polish changes** — `item-quality-guards`, `card-deck-aggregation`
   (decide), `card-deck-ui`.

## Artifacts

- Commits: `b894d17`, `e88b2dd`, `166f5e4`, `baef1d7` on `roadmap-v1`
- Change: `openspec/changes/ingest-integrity/` (complete, pending archive)
- Drafts: `openspec/changes/item-quality-guards/`,
  `openspec/changes/card-deck-ui/`, `openspec/changes/card-deck-aggregation/`
- Eval: `evals/usefulness/dyl/labels.jsonl`, `evals/usefulness/dyl/report.md`
- Live DB: `~/.lifekit/lifekit.db`; backup
  `~/.lifekit/backups/lifekit-poc-20261129.db`
- Previous handoff: `.devflow/handoffs/handoff_roadmap-v1_20261205-1747.md`

## Suggested skills

- `openspec-apply-change` — implement `card-generation`.
- `openspec-archive-change` — archive `ingest-integrity`.
- `test-driven-development` — cards stage and the extended replace guard.
- `verification-before-completion` — before marking slice 4 complete.
- `ponytail` — keep triggers/guards additive; no table rebuilds.

## How to check the state

- `git log --oneline main..roadmap-v1`
- `git status` (expect `dogfood/lifekit.db` modified; the impeccable bundle and
  Serena hooks untracked)
- `PYTHONPATH=. uv run pytest tests/ -q` (expect 141 pass, 1 known fail
  `test_split_dyl_pdf`)
- `uv run lifekit eval usefulness report dyl` (prints FAIL only because
  28 < 30 labels)
- `openspec list` (three new drafts plus `ingest-integrity`,
  `quote-grounding-citations`, and slices 4–6)
- `openspec validate item-quality-guards --strict` (and the deck changes)
