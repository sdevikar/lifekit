# Tasks — user-profile-coach-voice

## 1. Decide and build

- [ ] 1.1 Decide and record the profile fields, voice presets, book-tone derivation, and where the control lives.

- [ ] 1.2 Add local storage for the profile and the chosen voice; verify it survives restart and makes no network call.

- [ ] 1.3 Add the voice branch to the coach prompt and tests for each preset, match-book, and the fallback.

- [ ] 1.4 Build the header control and profile form; ask for a visual check.

## Verification

- [ ] The spec delta validates: `openspec validate <change-id>`.
- [ ] Tests named in the proposal pass, or the proposal states why the check is a human visual check.
- [ ] `docs/product/KANBAN.md` is updated when the slice ships.
