# Proposal — card-deck-aggregation

## Why

A stack only helps when its cards belong together. A wrong group buries a card
behind another and forces a flip for no reason. The user wants related content
grouped ("stack of cards could also be used to aggregate related content") but
does not yet know the criteria (2026-12-06). That rule has to be chosen before
card generation writes `deck_id`; guessing it in code would lock in a rule the
user never approved.

## What Changes

This is a **decision change**. It ships no app behavior:

- List the plausible grouping rules (author's explicit sequence, same passage,
  same section, model-chosen group at extraction, a group field in the
  extraction prompt, author cross-references).
- Measure them on the `dyl` items: how many decks each proposes, their sizes,
  and whether a human agrees the members are one idea.
- Pick one rule and record it in `docs/product/ROADMAP.md` as a new decision
  (D16), with why, what was given up, and when to revisit.
- Record the comparison in `docs/research/deck-aggregation-2026-12.md`.
- Hand the rule to `card-generation` (deck id, index, size limit, mixed types,
  which card is the interaction card).
- Delete the throwaway analysis scripts; keep the research note and the
  decision.

Not changing: the app, the schema, or the cards table. `card-deck-ui` can be
built and tested with hand-set `deck_id` values while this decision is open.

## Capabilities

### New Capabilities

None. No runtime behavior changes in this change.

### Modified Capabilities

None. The chosen rule changes `card-generation` later, in that change's spec.

## Impact

- `docs/product/ROADMAP.md` (new decision D16).
- `docs/research/deck-aggregation-2026-12.md` (the comparison and the choice).
- `openspec/changes/card-generation/design.md` and spec (the rule, after the
  decision).
- Throwaway analysis script under `/tmp/opencode`; not committed.
- Depends on the reviewed `dyl` items and on `card-deck-ui` (the consumer).
