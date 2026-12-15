# Proposal — user-profile-coach-voice

**Bucket:** v3 — after dogfood.
**Status:** Draft 2026-12-14 — the human has not approved this proposal.

## Why

v1 has one anonymous user and one coach voice. The wishlist (2026-12-14,
item 4) asks for a small user profile and a choice of coach personality, with
the option of a coach that matches the book author's tone. A fixed voice is
part of why replies feel generated; the profile is also the smallest useful
memory the product can keep without a social layer.

## What Changes

- Add a local profile: a display name (shown nowhere but settings), an
  optional one-line goal, and an optional preferred reply length. Stored in the
  local database; no cloud, no auth.
- Add coach voice presets: warm, direct, and socratic. The chosen voice applies
  to new replies only; existing thread messages are never rewritten.
- Add "match the book" as a fourth choice: build the reply prompt from a short
  excerpt of the card's book and describe its tone, or leave it out if the
  excerpt is a poor style sample. How the tone is derived is decided before
  build.
- A compact voice control lives in the feed header (no sidebar, D1); the
  profile form lives behind the same control.
- Record the choice as a product decision in ROADMAP; voice is not modelled as
  separate agents or routes.

## Not in this change

- No accounts, login, sync, avatars, or multiple users.
- No per-card voice switching and no separate coach per book.
- No model fine-tuning or personality training; only prompt-level tone.

## Capabilities

### New Capabilities

- `coach-voice`: see `specs/coach-voice/spec.md`.

### Modified Capabilities

- `card-comments` (coach reply prompt), `card-feed` (header control).

## Impact

- Schema: a `profile` row or `settings` table, additive in `init_db()`.
- Backend: `lifekit/serve/coach.py` (voice branch and book-tone excerpt),
  settings/profile routes in `lifekit/serve/server.py`.
- Frontend: header control, profile form, `useSettings` hook.
- Tests: each voice produces a distinct system instruction; profile values
  reach the prompt; a rejected unknown voice falls back to the default.
- Depends on: `card-comments`; book-tone depends on `book-model-v1` passages.
