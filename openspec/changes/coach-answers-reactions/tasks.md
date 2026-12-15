# Tasks — coach-answers-reactions

## 1. Decide and build

- [ ] 1.1 Decide and record the trigger set, throttle window, and interaction with a streaming comment reply.

- [ ] 1.2 Add the reaction-triggered reply path and a test for the throttle and for failure keeping the reaction.

- [ ] 1.3 Decide how the client learns about a reply it did not ask for (SSE or fetch on next view); implement the smaller one.

- [ ] 1.4 Ask for a visual check of a dislike-triggered reply and of a repeated tap.

## Verification

- [ ] The spec delta validates: `openspec validate <change-id>`.
- [ ] Tests named in the proposal pass, or the proposal states why the check is a human visual check.
- [ ] `docs/product/KANBAN.md` is updated when the slice ships.
