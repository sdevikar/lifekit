# Tasks — quote-grounding-citations

## 1. Span helper

- [ ] 1.1 Add `find_span(quote, passages)` to `lifekit/items/anchor.py`, using the single normalized section string from design D2 and returning start/end passage ids and offsets. Verify tests for a quote across a window boundary, a quote spanning three passages, and an invented quote.
- [ ] 1.2 Add a test that the passage attribution and offsets agree when a quote starts exactly at a passage boundary.

## 2. Wire the stage

- [ ] 2.1 Ground each candidate against the section's full passage list instead of the current window, and store `passage_id`, `quote_end_passage_id`, `quote_char_start`, and `quote_char_end`. Verify a stage test stores the full span for a grounded item and still rejects an invented quote.

## 3. Schema

- [ ] 3.1 Add `quote_end_passage_id TEXT`, `quote_char_start INTEGER`, and `quote_char_end INTEGER` to `items` via idempotent `ALTER TABLE ... ADD COLUMN` in `init_db()`. Verify a test on a populated DB keeps row counts, ids, and old values, with the new columns NULL.

## 4. Verification and docs

- [ ] 4.1 Add a round-trip test: slicing the section's normalized text from `quote_char_start` to `quote_char_end` equals the normalized quote.
- [ ] 4.2 Update `docs/arch/README.md` and `docs/arch/testing.md` with the citation fields and test count; verify the full suite shows only the known `test_split_dyl_pdf` failure.

## Workflow follow-up

- Confirm with the human whether slice 4 needs citation offsets now or only the start passage; if only the start passage, keep the implementation and defer the UI use.
- Archive the change after the fix is verified.
