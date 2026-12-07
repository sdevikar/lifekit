# Design — card-deck-ui

## Context

- feed-v1 returns flat entries `{id, type, title, card_ui, position, reaction,
  comment_hint}` in position order, 20 at a time, with `prev_cursor` and
  `next_cursor`. Reactions live in `card_state` keyed by card id. card-comments
  attaches one thread to a card id.
- Cards have dense positions per book and stable ids (card-generation).
- The feed is one column; there is no second layout (ROADMAP D1). Motion follows
  D15: about 175 ms for small changes, 410 ms for entrances and exits, transform
  and opacity only, reduced motion respected.

## Goals / Non-Goals

**Goals:**
- A short sequence reads as one unit without hiding any card.
- The user can flip through it quickly, with a pointer, a finger, or a keyboard.
- One reaction and one thread per stack, so the user judges the idea, not its
  parts.
- Plain cards are untouched.

**Non-Goals:**
- No grouping rule (card-deck-aggregation decides it).
- No new card type, no model call, no view-time generation.
- No nested stacks, no horizontal feed paging (flipping is inside a stack only).
- No reordering during dogfood; the book's order stays.

## Decisions

### D1. Grouping lives on the card row

```sql
ALTER TABLE cards ADD COLUMN deck_id TEXT;
ALTER TABLE cards ADD COLUMN deck_index INTEGER;
```

A deck is the consecutive run of active cards with the same non-null `deck_id`,
ordered by `position`. `deck_index` is the card's place in that run (0-based);
the stage that assigns grouping fills both. No `decks` table: a deck has no
state of its own, and `count(*)` gives its size.

`deck_id` must be stable across runs, like `card_id` (A28). Aggregation decides
what it is derived from; the UI only needs equality.

The API groups only **consecutive** cards. If the same `deck_id` appears in two
runs, those runs are separate stacks; a non-consecutive group is a generation
bug, and the API degrades it to plain cards rather than joining it across other
cards.

### D2. Feed payload and paging

Each entry keeps its current shape and adds:

```json
"deck": {"id": "…", "index": 1, "size": 3}
```

`null` for a plain card. `total` counts feed units (a deck counts once), because
the header says how many things there are to read.

Paging: when a page would end in the middle of a deck, the server includes the
rest of that deck before computing `next_cursor`. `next_cursor` is the position
after the last returned card. So a deck is never split, and no client-side
stitching is needed.

The client groups consecutive entries with the same `deck.id`. No extra request
per deck.

### D3. The last card is the interaction card

The last card in a deck (`index == size - 1`) owns the user's response:

- Its reaction is the deck's reaction (`card_state` on that card id).
- Its comment thread is the deck's thread (card-comments).
- It shows the interaction prompt above the reaction bar: one line of copy and
  a button that focuses the comment box.

Earlier cards in the deck render read-only: no reaction bar, no thread, still
fully readable and quoted.

Why the last card and not a new row: it needs no new table, no new card type,
and no model call; the last card is already the action step in a sequence. Why
one reaction for the whole deck: the user judges the idea, and a per-card
reaction would let one idea collect mixed signals with no place to show them.
Alternatives rejected: a separate `decks` table with its own state (a second
unit to page and sync), and one thread per member card (splits one idea's
response).

### D4. Stack rendering

`DeckStack` renders:

- The top card through the existing `FeedCardView` (OpenUI renderer +
  `CardContext`).
- Up to two peeking layers behind it: same corner radius as the card, offset by
  a few pixels, `aria-hidden`, no shadow stacking (D15: one shadow or one
  hairline, not both).
- A counter, "2 of 3", and dots. The dots are buttons with accessible names.
- A visible "Next card" / "Previous card" control for keyboard and assistive
  tech; arrow keys and horizontal swipe do the same. A drag has to pass a
  threshold (~40 px) to flip; below it, the stack springs back.
- Focus moves to the new top card after a flip and stays inside the stack.

Motion: the outgoing card moves and fades over ~175 ms; the incoming card
enters over ~410 ms (D15). Only `transform` and `opacity`. Under
`prefers-reduced-motion: reduce`, the flip is instant.

### D5. Degradation

- No `deck` field or `deck: null` → the current plain card path, unchanged.
- A deck of size 1 → plain card (no counter, no stack chrome).
- A group that is not consecutive → plain cards.
- Missing members (server bug) → render what arrived as plain cards; never show
  a counter that promises a card that is not there.

### D6. What the aggregation change must provide

`card-deck-aggregation` decides, and card generation then guarantees:

- `deck_id` is stable and derived from content, not row order.
- Members are consecutive in position.
- A deck has at least 2 cards and a size limit (to be decided).
- The last card is a real action card (practice, habit, reflect, or question),
  not an insight that merely ends a sequence.

## Risks / Trade-offs

- [A two-card deck is more work to flip than to scroll] → the aggregation
  decision sets a minimum size; if it stays 2, keep the flip cheap and obvious.
- [A deck hides cards behind the top card] → the counter and dots make the rest
  discoverable; the peeking edges show there is more.
- [One reaction per deck hides disagreement with one member] → accepted; the
  user can comment on the card that bothers them, and the thread is the record.
- [Position order alone defines membership] → aggregation must keep members
  consecutive; the API degrades instead of joining across other cards.

## Migration Plan

1. `init_db()` adds the two nullable columns; existing rows get `NULL` and
   render as plain cards.
2. Card generation fills the columns in a later run; nothing changes until it
   does.
3. Rollback: stop writing `deck_id`; the columns stay and are ignored.
