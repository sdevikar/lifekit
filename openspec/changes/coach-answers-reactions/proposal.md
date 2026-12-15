# Proposal — coach-answers-reactions

**Bucket:** v2 — after dogfood.
**Status:** Draft 2026-12-14 — the human has not approved this proposal.

## Why

Today the coach replies only to a written comment. A reaction is also a
signal: dislike or "think" on a card says something the user did not put into
words. The wishlist (2026-12-14, item 3) asks the coach to respond to reactions
as well. This is a behavior change with a real risk of noise, so the rules have
to be explicit before code.

## What Changes

- A reaction on a card or a coach reply can trigger one short coach message
  in that card's thread, stored like any coach reply so retry, reactions, and
  grounding apply unchanged.
- Trigger set and throttle are decided before build. Draft rule: reply only to
  dislike, think, sad, and surprise; never more than one reaction-triggered
  reply per card per 24 hours; never while a comment reply is streaming.
- The message may ask one question ("What did not land?") and must not repeat
  the card's text.
- If the model call fails, the reaction stays and no error is shown; the next
  reaction or comment can retry.
- The card is marked responded as a comment does today.

## Not in this change

- No reply to like or love by default (decided in the trigger set).
- No notification for a reaction-triggered reply yet (v4).
- No new thread type or side channel; the card thread is the only place.

## Capabilities

### New Capabilities

- `reaction-replies`: see `specs/reaction-replies/spec.md`.

### Modified Capabilities

- `card-reactions` (from `reaction-set`): a stored reaction can now cause a
  reply; the value set does not change.

## Impact

- Backend: `lifekit/serve/comments.py` (trigger path), `lifekit/serve/coach.py`
  (prompt branch), `lifekit/serve/server.py` (reaction route fans out).
- Frontend: no new component; the thread shows the message. `useComments`
  may need to poll or receive the reply when it was triggered by a reaction
  instead of a comment; decide SSE vs. fetch-on-next-view.
- Tests: trigger rules, throttle, failure keeps the reaction, no duplicate
  reply for repeated taps.
- Depends on: `reaction-set`, `card-comments`.
