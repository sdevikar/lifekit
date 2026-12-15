# Tasks — rich-media-cards

## 1. Decide and build

- [ ] 1.1 Decide the asset directory, allowed types and sizes, and the manifest shape; record them in the proposal.

- [ ] 1.2 Add the columns, the read-only asset route with a traversal guard, and ingest manifest support; test both refusals.

- [ ] 1.3 Add the OpenUI image component and the missing-asset fallback.

- [ ] 1.4 Ask for a visual check of an image card, a GIF with reduced motion, and a missing asset.

## Verification

- [ ] The spec delta validates: `openspec validate <change-id>`.
- [ ] Tests named in the proposal pass, or the proposal states why the check is a human visual check.
- [ ] `docs/product/KANBAN.md` is updated when the slice ships.
