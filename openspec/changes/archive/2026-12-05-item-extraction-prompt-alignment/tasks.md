# Tasks — item-extraction-prompt-alignment

## 1. Prompt

- [x] 1.1 Add a per-kind required-fields table to `EXTRACT_SYSTEM` in `lifekit/items/prompts.py`: insight `body` (≤ 80 words) + `why_it_matters`; practice `purpose` + `steps` (1–12); habit `behavior` + `cadence` exactly `daily` or `weekly` + `how_to_start`; reflect `prompt`; activity kinds need `author_instructs`. Verify every required field name appears in the prompt.
- [x] 1.2 Add the drift guard to `tests/test_items.py`: derive required fields from each content model (`model_fields` where `is_required()`) and assert each name plus `"80"`, `"daily"`, `"weekly"` appears in `EXTRACT_SYSTEM`. Verify `uv run pytest tests/test_items.py -q` passes.
- [x] 1.3 Temporarily remove one required field name from the prompt and verify the guard test fails; restore it. This proves the guard catches drift.

## 2. Verification

- [x] 2.1 Run the items stage on one section of a **copy** of the real DB with the home Ollama, compare the `rejected_invalid` rate with the 2,271-row baseline, and record the summary. Do not modify `dogfood/lifekit.db` or `/tmp/opencode/test3.db`.
- [x] 2.2 Update `docs/arch/testing.md` with the new test and test count; verify the full suite still shows only the known `test_split_dyl_pdf` failure.

## Workflow follow-up

- Present the measured invalid-rate change to the human before archiving.
- Archive the change after the prompt fix is confirmed and the docs are true.
