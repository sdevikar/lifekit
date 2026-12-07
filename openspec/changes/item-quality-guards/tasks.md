# Tasks — item-quality-guards

## 1. Dedupe

- [ ] 1.1 Add `lifekit/items/dedupe.py`: fingerprint (D1), merge later copies, set `merged_into_key`. Verify tests for the same idea in two chapters, identical quotes across chapters, and two different ideas that must both stay `kept`.
- [ ] 1.2 Add the near-duplicate pass (D2): same type, token-set Jaccard ≥ 0.9, ≥ 12 tokens. Verify a paraphrase merges and a pair with similar words but different content stays separate.
- [ ] 1.3 Call dedupe in `run_items_stage` after `consolidate_book` and before the judge. Verify `merged_into` is filled for every merged row and the summary counts change.

## 2. Clarity guard

- [ ] 2.1 Add `has_clear_intent(card_type, content)` with the D3 minimums; store failures as `rejected_invalid` with a reason starting `unclear content`. Verify one rejection per type and one real item that must pass.
- [ ] 2.2 Verify the reviewed placeholder practice (purpose `None`, no steps) is rejected and a real practice stays `kept`.

## 3. Review labeler

- [ ] 3.1 Print the per-type content blocks from D4 instead of `summary`. Verify a practice label shows the purpose and first step and prints no `None`.

## 4. Verification

- [ ] 4.1 Run `PYTHONPATH=. uv run pytest tests/ -q`; only the known `test_split_dyl_pdf` failure remains.
- [ ] 4.2 Record the before/after kept and merged counts in `docs/product/KANBAN.md`. Do not re-extract the book as part of this change.

## Follow-up

- When the guards are proven on a fresh run, decide whether `consolidate_book` still earns its model calls (D5).
