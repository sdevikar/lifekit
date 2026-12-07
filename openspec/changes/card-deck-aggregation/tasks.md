# Tasks — card-deck-aggregation

## 1. Data and candidate rules

- [ ] 1.1 Export the `dyl` kept items (type, title, section, position, quote) to `/tmp/opencode`; verify the count matches the database.
- [ ] 1.2 Write a throwaway script for rule A (author's explicit sequence); verify it prints proposed decks with members and sizes.
- [ ] 1.3 Add rules B (same passage) and F (author cross-reference); verify each prints a comparable list.
- [ ] 1.4 Add rule D (model group id at extraction) only if A's sampled precision is below 0.9 or coverage is too low.

## 2. Evaluate

- [ ] 2.1 Sample 20 proposed decks per surviving rule and have the human mark "same idea / not"; record precision.
- [ ] 2.2 Record deck count and size distribution per rule in `docs/research/deck-aggregation-2026-12.md`.

## 3. Decide and hand off

- [ ] 3.1 Write ROADMAP decision D16: the rule, size limits, mixed types, interaction card, `deck_id` derivation, and what happens when a member disappears; include why, gave up, and revisit trigger.
- [ ] 3.2 Update `openspec/changes/card-generation/` (design and spec) with the `deck_id`/`deck_index` rule and its tests.
- [ ] 3.3 Answer the open questions with the user before marking D16 approved; the human approves, not the agent.
- [ ] 3.4 Delete the throwaway scripts; keep the research note and the decision.
