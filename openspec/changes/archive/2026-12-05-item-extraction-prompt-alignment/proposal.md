# Proposal — item-extraction-prompt-alignment

## Why

The extractor rejects most of what it extracts, and the prompt is the cause.
Evidence from a fresh `dyl` run (`/tmp/opencode/test3.db`): 2,271 of 3,852
candidates are `rejected_invalid`, and 2,100 of those cite a missing
`why_it_matters`. The field is present in only 1,078 of 3,238 insight rows.

`lifekit/cards/types.py` requires `body` and `why_it_matters` for an insight,
caps `body` at 80 words, allows only `daily`/`weekly` cadence, and requires a
`prompt` for reflect. `lifekit/items/prompts.py` calls every content field
"optional" and never states those limits. The model follows the prompt; the
validator then rejects the result. The cost is a long model run with a much
smaller `kept` pool for the usefulness gate.

## What Changes

- State the required content fields and limits per kind in `EXTRACT_SYSTEM`:
  insight needs `body` (at most 80 words) and `why_it_matters`; practice needs
  `purpose` and `steps`; habit needs `behavior`, `cadence` exactly `daily` or
  `weekly`, and `how_to_start`; reflect needs `prompt`; question needs
  `question` and `author_answer` when generated.
- Keep the flat JSON schema and `validate_card` strict. No fallback that
  fabricates missing content.
- Add a test that derives the required fields from the card content models and
  asserts each name appears in the prompt, so prompt and validator cannot drift
  apart again.
- No schema change. No re-extraction. Existing items stay as they are; the
  change applies to the next items run.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None at the main-spec level. The behavior is already specified by the
in-flight `item-extraction-v2` change (`item-extraction` capability); this
change makes the implementation meet it, so the change sets `skip_specs: true`.

## Impact

- `lifekit/items/prompts.py`
- `tests/test_items.py`
- Affects only future items runs; `dogfood/` and `/tmp/opencode/test3.db` are
  untouched.
