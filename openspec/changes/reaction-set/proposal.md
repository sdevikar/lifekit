# Proposal — reaction-set

**Bucket:** v1 polish — build before dogfood starts.
**Status:** Draft 2026-12-14 — the human has not approved this proposal.

## Why

Like and dislike on a card is a verdict on usefulness, not a reaction to an
idea. The wishlist (2026-12-14, item 2) asks for a small reaction set, the way a
social app lets a person respond with more than approve or reject. The dogfood
exit check currently counts dislikes; that measure has to be re-expressed when
this lands.

## What Changes

- Replace the two-state like/dislike control with a reaction set. Proposed
  set: like, love, surprise, think, sad, dislike. The human confirms the final
  set before build.
- One reaction per card and one per coach reply (replacing the current value,
  not adding), with none meaning "no reaction".
- The control shows the chosen reaction; tapping again clears it. A palette
  opens on hover on desktop and on tap on the phone; Escape and outside-tap
  close it.
- Extend the stored values on `card_state.reaction` and `messages.reaction`;
  existing `like`/`dislike` rows stay valid and render unchanged.
- Server validates the value against the set and returns the stored reaction.
- Restate the dogfood exit check in ROADMAP: "at most 20% of reacted cards get
  dislike" instead of every dislike being a negative. The human confirms the
  exact measure.

## Not in this change

- No reaction on individual comments (only cards and coach replies).
- No coach reply to a reaction (that is `coach-answers-reactions`, v2).
- No animation of reaction bursts, counters, or who reacted.

## Capabilities

### New Capabilities

- `card-reactions`: see `specs/card-reactions/spec.md`.

### Modified Capabilities

None — this change owns `card-reactions`.

## Impact

- Schema: no new columns. `card_state.reaction` and `messages.reaction` are
  text; the allowed values widen. A guarded migration is unnecessary.
- Backend: `lifekit/serve/server.py` (validation), `lifekit/serve/feed.py`
  (payload), `lifekit/serve/comments.py` (reply reaction).
- Frontend: `frontend/src/components/feed/ReactionBar.tsx` and its two call
  sites; keyboard and outside-tap handling.
- Tests: server accepts each value and rejects unknown ones; existing rows
  still render. Visual check of the palette on desktop and phone.
- Depends on: `feed-v1`, `card-comments`.
