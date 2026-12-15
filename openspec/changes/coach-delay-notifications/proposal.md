# Proposal — coach-delay-notifications

**Bucket:** v4 — after dogfood.
**Status:** Draft 2026-12-14 — the human has not approved this proposal.

## Why

The wishlist (2026-12-14, item 8) asks for two things that make the coach
feel present: a natural pause before the reply appears, and a way to get back
to the card where a reply landed. Today a reply starts instantly and there is
no signal outside the open thread.

## What Changes

- Hold the reply's visible start for a short randomized delay while the
  typing dots run: draft 1.5–4 s, scaled by reply length and capped. The model
  call runs during the delay; the delay SHALL NOT make a slow reply slower.
- When a reply arrives for a card that is not on screen (another tab, app in
  background), request a local notification once permission is granted; the
  notification names the card and opens the app scrolled to that card's thread.
- In-app, mark the card with a quiet unread dot; the thread clears it on open.
- Permission is asked only after the first reply that would have notified, and
  a refusal is respected without asking again.
- Quiet hours and a global off switch (decided before build).

## Not in this change

- No push server, no cloud messaging, no email or SMS.
- No notification for reaction-triggered replies until v4's release ships.
- No fake per-token delay; only the start of the reply is held.

## Capabilities

### New Capabilities

- `coach-timing-notifications`: see `specs/coach-timing-notifications/spec.md`.

### Modified Capabilities

- `coach-presence` (dots stay while the reply is held), `card-comments`
  (arrival signal), `card-feed` (unread flag).

## Impact

- Backend: `lifekit/serve/comments.py` (hold start), `feed.py` (unread).
- Frontend: notification permission flow, service worker or Web Notifications,
  deep-link scroll/focus, unread dot.
- Tests: delay never delays an already-slow reply; permission refusal stops
  prompts; deep link focuses the card.
- Depends on: `coach-typing-indicator`, `card-comments`; real notifications
  pair with the Android client (v5).
