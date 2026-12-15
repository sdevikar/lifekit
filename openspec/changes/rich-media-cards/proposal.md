# Proposal — rich-media-cards

**Bucket:** v3 — after dogfood.
**Status:** Draft 2026-12-14 — the human has not approved this proposal.

## Why

Every card is text and a quote. The wishlist (2026-12-14, item 6) asks for
richer cards that can hold pictures and GIFs, so an exercise can show a diagram
and an idea can show the figure it came from. The renderer already accepts
OpenUI components; what is missing is where an asset lives, how it is served,
and what a card does when the asset is gone.

## What Changes

- Allow a card's content to reference media: an image or GIF with alt text
  and an optional caption. One media item per card in this slice.
- Store assets under a local directory (default `~/.lifekit/assets/`), with the
  file name recorded on the card; the feed API serves them read-only with a
  cache header. No cloud storage.
- Add an image component to the OpenUI library used by the card renderer, with
  alt text required and a caption slot.
- Ingest may attach media only from an explicit local manifest next to the
  book; no scraping and no model-chosen URLs.
- Limit type and size (decided before build); a missing or rejected asset
  degrades to its caption and never breaks the card.
- Animated GIFs honour `prefers-reduced-motion` (show a static first frame).

## Not in this change

- No video, audio, embeds, or external URLs in a card.
- No upload UI in this slice; the manifest is the only source.
- No generated images and no model-written layouts (existing v3 item).

## Capabilities

### New Capabilities

- `card-media`: see `specs/card-media/spec.md`.

### Modified Capabilities

- `card-generation` (content shape), `card-feed` (payload may carry media),
  `card-comments` (coach context may mention the caption, not the image).

## Impact

- Schema: `cards.media_path` (nullable) and `cards.media_alt`, additive.
- Backend: asset directory setting, a read-only asset route, ingest manifest
  reader, size/type guard.
- Frontend: OpenUI image component, `FeedCardView` fallback path.
- Tests: missing asset degrades, oversized/unknown type rejected, path traversal
  refused, alt text required. Visual check of an image and a GIF.
- Depends on: `card-generation`, `book-model-v1` (source figures).
