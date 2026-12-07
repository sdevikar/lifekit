# Tasks — card-deck-ui

## 1. Data and feed

- [ ] 1.1 Add `deck_id` and `deck_index` to `cards` as nullable `ALTER TABLE` columns in `init_db()`; verify a populated copy keeps its rows and renders every card as plain.
- [ ] 1.2 Add `deck: {id, index, size} | null` to the feed entry and group only consecutive runs; verify a three-card deck and a non-consecutive pair.
- [ ] 1.3 Make paging include the rest of a deck at a page boundary; verify `next_cursor` points after the last member and no deck is split.

## 2. Frontend

- [ ] 2.1 Add `DeckStack.tsx`: top card, up to two peeking layers, counter and dots; verify a one-card stack falls back to a plain card.
- [ ] 2.2 Add swipe/drag (40 px threshold), arrow keys, and "Next/Previous card" buttons with accessible names; verify keyboard-only navigation.
- [ ] 2.3 Add the last-card interaction prompt that focuses the comment box; verify no reaction bar or thread on earlier cards.
- [ ] 2.4 Apply D15 motion and `prefers-reduced-motion`; verify a flip is instant with reduced motion enabled.

## 3. Reactions and thread

- [ ] 3.1 Route the stack's reaction to the last card's `card_state`; verify one reaction shows for the stack and none on earlier cards.
- [ ] 3.2 Route the comment thread to the last card after `card-comments` lands; verify one thread per stack.

## 4. Verification

- [ ] 4.1 Feed API tests for grouping, degradation, and boundary paging pass.
- [ ] 4.2 Ask for a visual check on the stack, the flip, and reduced motion; state what was verified by machine and what the human checked.
- [ ] 4.3 Update `docs/product/KANBAN.md` with the shipped slice and test count.

## Follow-up

- Grouping stays empty until `card-deck-aggregation` decides the rule and card generation fills the columns. This change is testable with hand-set `deck_id` values.
