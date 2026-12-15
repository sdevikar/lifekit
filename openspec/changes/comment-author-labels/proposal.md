# Proposal — comment-author-labels

**Bucket:** v1 polish — build before dogfood starts.
**Status:** Draft 2026-12-14 — the human has not approved this proposal.

## Why

Coach replies carry a "Coach" label; the user's prose carries no label. In a
two-voice thread the user's words should be identifiable at a glance. The
wishlist (2026-12-14, item 5) asks to name the user explicitly as the other
voice. The product has one local user and no social features, so the label is
fixed and carries no profile.

## What Changes

- Show "You" above the user's message, matching the "Coach" label above a
  reply. The stored role stays `user`; only the visible label is added.
- Keep the current typography and spacing; the label uses the same secondary
  token as "Coach".
- No other identity, avatar, or name setting in v1.

## Not in this change

- No profile, display name, or avatar (that is
  `user-profile-coach-voice`, v3).
- No change to message storage, ordering, or the API.

## Capabilities

### New Capabilities

- `comment-thread`: see `specs/comment-thread/spec.md`.

### Modified Capabilities

None.

## Impact

- Frontend: `frontend/src/components/feed/CommentThread.tsx` only.
- Tests: none at the API layer; the visual check covers both voices.
- Depends on: `card-comments`.
