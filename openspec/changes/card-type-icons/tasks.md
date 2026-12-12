# Tasks — card-type-icons

## 1. Badge icon

- [x] 1.1 Add a small inline-SVG icon component keyed by card type and render it in the `FeedCard` badge (D1–D3). Verify with `npx next build` and `npx eslint src`; check all five types render their glyph.

## 2. Verification

- [x] 2.1 Run `PYTHONPATH=. uv run pytest tests/ -q`; only the known `test_split_dyl_pdf` failure remains.
- [ ] 2.2 Ask the human to look at `/feed` with all five types on desktop; phone width is deferred (handoff 2026-12-12).
