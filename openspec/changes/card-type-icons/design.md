# Design — card-type-icons

## Context

`FeedCard` (`frontend/src/lib/cardLibrary.tsx`) draws
`<span className="lk-badge">{BADGES[type]}</span>`. The renderer passes the
type from the stored `card_ui` program, so all five types already reach this
one component. `.lk-badge` (`globals.css`) is `inline-flex` with muted text
color and a `--lk-badge-bg` fill.

## Goals / Non-Goals

**Goals:**
- A reader can tell a card's type from its shape without reading the label.
- The badge looks unchanged in both themes; no new tokens.

**Non-Goals:**
- Per-type badge colors. That needs new light/dark tokens and an AA check
  (DESIGN.md), and DESIGN.md's rule is icon *or* label — the label is
  already there.
- Icons anywhere else (reaction bar, disliked row).
- Changing the generated OpenUI prompt or schema; the icon is presentation
  inside an existing component.

## Decisions

### D1. Inline SVG, not an icon dependency

Five `path`/`circle` groups copied from Lucide (ISC) into one small component
in `cardLibrary.tsx`. Adding `lucide-react` for five icons is a dependency
the project would carry forever; the project already has no icon library.

### D2. Mapping

| Type | Icon | Reason |
|------|------|--------|
| insight | lightbulb | an idea |
| practice | checklist | the card lists steps |
| habit | loop arrows | repetition |
| reflect | pen | a writing prompt |
| question | question mark in a circle | the card asks, then reveals |

### D3. Presentation only

12px, `stroke="currentColor"`, `aria-hidden="true"`, a 6px gap before the
label. Unknown types render the label without an icon (same fallback as
`BADGES[type] ?? type`).
