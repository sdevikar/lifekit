# Proposal — card-comment-overlay

**Bucket:** v2 — after dogfood.
**Status:** Draft 2026-12-14 — the human has not approved this proposal.

## Why

The thread currently opens inline under the card: the card grows, the feed
shifts, and browsing comments changes the reading rhythm. The wishlist
(2026-12-14, item 7) asks for the social-app pattern: a comment icon on the
card, the card and its thread open over the feed, closing returns the card to
its compact form, and whatever was typed persists. That is a UX change to the
one screen v1 has, not a new screen.

## What Changes

- Add a comment icon with the thread count to each card's action row.
- Tapping it opens an overlay: the card plus the full thread, above a dimmed
  feed. Escape, a close control, or a tap outside closes it and returns focus
  to the icon. The feed keeps its scroll position.
- The composer lives inside the overlay, with the send button inside the text
  field. Draft text survives closing, reopening, and a reload: keep one draft
  per card locally.
- On the phone the overlay is a full-height sheet; desktop keeps the card
  width centred.
- The overlay does not change the page URL in this slice.
- Motion follows D15; reduced motion opens and closes instantly.

## Not in this change

- No comment bubble on individual coach replies.
- No deep link or notification to an open overlay (v4).
- No change to how a comment is stored or how the coach replies.

## Capabilities

### New Capabilities

- `card-comment-panel`: see `specs/card-comment-panel/spec.md`.

### Modified Capabilities

- `card-comments`: the thread is still one per card, now opened in a panel;
  the inline "View all N comments" path moves into the panel.

## Impact

- Frontend: `FeedCardView.tsx` (icon and count), `CommentThread.tsx`
  (panel variant), `CommentBox.tsx` (send inside the field), new
  `CommentPanel.tsx`, focus trap and scroll lock, `useComments.ts` (draft),
  `localStorage` keyed by card id.
- Removed: the inline expand path on the feed card.
- Tests: `test_useComments.mjs` gains draft persistence; a small check for the
  focus return. Visual check of open/close, keyboard, phone sheet, and reload.
- Depends on: `card-comments`, `feed-v1` (`comment_count`).
