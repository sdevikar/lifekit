# Tasks — reaction-set

## 1. Decide and build

- [ ] 1.1 Confirm the final reaction set and the restated dogfood measure with the human; record both in the proposal before build.

- [ ] 1.2 Widen server validation and the feed/reply payloads; verify every value round-trips and an unknown value is rejected.

- [ ] 1.3 Rebuild `ReactionBar` as a palette with a chosen state, keyboard support, and outside-tap close; verify both card and reply call sites.

- [ ] 1.4 Update the dogfood exit check wording in ROADMAP and KANBAN.

- [ ] 1.5 Ask for a visual check on desktop and phone; state what was machine-checked.

## Verification

- [ ] The spec delta validates: `openspec validate <change-id>`.
- [ ] Tests named in the proposal pass, or the proposal states why the check is a human visual check.
- [ ] `docs/product/KANBAN.md` is updated when the slice ships.
