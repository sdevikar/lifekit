# Proposal — coach-typing-indicator

**Bucket:** v1 polish — build before dogfood starts.
**Status:** Draft 2026-12-14 — the human has not approved this proposal.

## Why

A pending coach reply today shows the sentence "Coach is writing…" in the
reply slot. It reads as a stalled request and does not look like a person
answering. The wishlist (2026-12-14, item 1) asks for the social-app signal:
three dots that animate while the reply is on its way.

## What Changes

- While a coach reply is pending and has no text yet, show three dots in a
  staggered bounce instead of the "Coach is writing…" sentence.
- Keep a screen-reader status: "Coach is thinking" (the dots are decorative).
- Under `prefers-reduced-motion: reduce`, show the dots static, with the text
  status visible.
- The dots stop the moment the first token arrives; streaming text is unchanged.
- Reuse the existing `--lk-*` tokens and D15 motion rules; no new colour.

## Not in this change

- No artificial delay before the reply starts (that is
  `coach-delay-notifications`, v4).
- No read receipts, presence, or "coach is online" state.
- No change to the feed API, the SSE events, or the database.

## Capabilities

### New Capabilities

- `coach-presence`: see `specs/coach-presence/spec.md`.

### Modified Capabilities

None.

## Impact

- Frontend: `frontend/src/components/feed/CommentThread.tsx` (replace the
  pending paragraph), one small `TypingDots` component, `globals.css` keyframes.
- Tests: no API change. Machine check is the component under reduced motion;
  the animation itself needs a human visual check.
- Depends on: `card-comments`.
