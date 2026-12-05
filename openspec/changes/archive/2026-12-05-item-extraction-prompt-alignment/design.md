# Design — item-extraction-prompt-alignment

## Context

See `proposal.md` → Why. The relevant code:

- `EXTRACT_SCHEMA` is a flat object list. `validate_candidate()` maps `kind` to
  a card type and calls `validate_card()`.
- `InsightContent` requires `body` and `why_it_matters`; `PracticeContent`
  requires `purpose` and `steps` (1–12); `HabitContent` requires `behavior`,
  `cadence` (`daily` or `weekly`), and `how_to_start`; `ReflectContent`
  requires `prompt`.
- `validate_card()` separately caps an insight `body` at 80 words.
- The JSON schema cannot express per-kind conditional requirements, so the
  prompt is the only place the model learns them.

## Goals / Non-Goals

**Goals:**
- Make the model produce valid content on the first call without weakening
  validation.
- Keep prompt and validator from drifting apart again.

**Non-Goals:**
- No per-kind union schema: `item-extraction-v2` D3 rejected it because the
  flat shape is easier for the local model.
- No repair retry in this change.
- No change to the judge, the eval, or the stored items.

## Decisions

### D1. The prompt is the contract

Add a short per-kind table to `EXTRACT_SYSTEM` that names the required fields,
the exact cadence values, and the 80-word body limit. Keep `validate_card()`
strict and keep the flat schema.

Alternatives rejected:

- **Per-kind `oneOf` schema.** Reverses the earlier design and makes the model
  choose a shape before writing.
- **Derive `why_it_matters` from `summary`.** Fabricates content and hides low
  quality from the judge.
- **Relax `InsightContent`.** Lowers the bar the usefulness eval exists to
  measure.

### D2. Drift-guard test

Add a unit test that imports each card content model, reads its required
fields (`model_fields` where `is_required()`), and asserts every name appears
in `EXTRACT_SYSTEM`. Assert `"80"`, `"daily"`, and `"weekly"` are present too.
The test makes no model call. A new required field fails the test until the
prompt names it.

### D3. No repair retry yet

The old extractor retries on validation errors; v1 does not. A retry adds code
and model calls. Land the prompt change, measure the invalid rate on a small
real-model sample, and add a retry only if the rate stays material.

## Risks / Trade-offs

- [The model still ignores the prompt] → the drift test cannot test the model.
  Verify with a small real-model sample on a copy of the DB; the existing DB is
  untouched.
- [The prompt grows] → the table is about ten lines; acceptable.
- [Cadence still drifts] → the prompt names the two exact values. If it still
  drifts, a normalizer for "every day"/"each week" is a follow-up.

## Migration Plan

No data migration. Deploy the prompt change; every existing item keeps its
rows. Roll back by reverting `prompts.py`; `runs.prompt_hash` records which
prompt produced each run.
