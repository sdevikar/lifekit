# Proposal — card-type-icons

## Why

A card's type is shown only as a text badge ("Insight", "Practice", …). The
five types are visually indistinguishable at a glance while scrolling, so the
reader has to read every badge. A glyph makes the type readable without
reading, which matters most on a phone.

## What Changes

- `FeedCard` in `frontend/src/lib/cardLibrary.tsx` shows an inline SVG icon in
  the type badge, before the label: lightbulb (insight), checklist (practice),
  loop (habit), pen (reflect), question mark (question).
- The icon inherits the badge's text color; it is `aria-hidden` because the
  label already names the type.
- No API change: `card.type` is already in `/api/feed`, and the stored
  `card_ui` programs already pass it to `FeedCard`.
- No new dependency: five inline SVGs (Lucide path data, ISC) instead of
  `lucide-react`.
- No new color tokens; both themes keep the current badge color.
