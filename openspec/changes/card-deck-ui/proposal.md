# Proposal — card-deck-ui

## Why

Today the feed's unit is one card. Some ideas only work as a short sequence: an
exercise and its follow-up, a framework with steps, or one idea the book
develops over several points. As separate feed cards they lose their thread; as
one card they would be too long to read.

The user asked on 2026-12-06 for cards stacked so they can flip through them,
with the last card asking for a response, and for related content to be grouped.
The grouping criteria are decided separately in `card-deck-aggregation`. This
change builds the UI for whatever grouping the cards carry. It is polish after
the first working feed (slices 5 and 6), not part of them.

## What Changes

- Add two nullable columns to `cards`: `deck_id` and `deck_index`. Cards with a
  null `deck_id` behave exactly as today.
- The feed payload gains `deck: {id, index, size} | null` per card. A page never
  splits a deck: if a page ends inside one, the rest of the deck is included.
- Render a deck as one stack: the top card, up to two peeking edges, and a
  "2 of 4" counter. Swipe or drag left/right, or use the arrow keys, to flip.
  Flip animation follows the D15 motion rules and is instant under reduced
  motion.
- The last card of a deck is the interaction card: it shows a one-line prompt
  ("Try this", "What will you do?") with a button that focuses the comment box.
  No new card type and no model call.
- One reaction and one comment thread per deck, stored on the interaction card.
  Earlier cards in the deck show neither.
- A card with no `deck_id`, or with a `deck_id` that is not consecutive in
  position order, renders as a plain card.

## After this slice

What you will see in the app:
- Related cards sit in one stack. Flip with a swipe or the arrow keys; a small
  counter shows where you are.
- The last card asks you to do or answer something and opens the comment box.
- One like/dislike and one comment thread per stack.
- Every card that is not in a stack looks and behaves as it does today.

What is not there yet (expected, not a bug):
- No grouping rule. Until `card-deck-aggregation` lands and card generation
  fills `deck_id`, every card is a one-card stack (a plain card).
- No decks that mix card types if the aggregation decision forbids them.

## Capabilities

### New Capabilities

- `card-deck`: which cards the feed shows together as one stack, how the user
  moves through a stack, and where a stack's reaction and comment thread live.

### Modified Capabilities

None. `openspec/specs/` holds no capabilities yet; feed-v1 and card-comments are
in-flight changes, not main specs.

## Impact

- Schema: `cards.deck_id`, `cards.deck_index` (additive `ALTER TABLE` in
  `init_db()`, no rebuild).
- Backend: `lifekit/serve/feed.py` (entry shape, no-split paging),
  `lifekit/serve/server.py` (serialization).
- Frontend: new `frontend/src/components/feed/DeckStack.tsx`; changes to
  `FeedCardView.tsx`, `ReactionBar.tsx`, and `useFeed.ts`.
- Tests: feed API deck grouping and paging; a frontend check for the stack and
  keyboard navigation.
- Depends on: `card-generation` (the columns and later the grouping),
  `feed-v1` (feed payload and paging), `card-comments` (the thread).
- Lands after slice 6.
