# Tasks — card-comment-overlay

## 1. Decide and build

- [ ] 1.1 Add the comment icon and count to the card action row; verify it matches `comment_count`.

- [ ] 1.2 Build `CommentPanel` with overlay/sheet layout, Escape, outside tap, scroll lock, focus trap, and focus return.

- [ ] 1.3 Move the composer and thread into the panel; put the send control inside the field.

- [ ] 1.4 Persist one draft per card in `localStorage`, clear on send; extend `test_useComments.mjs`.

- [ ] 1.5 Ask for a desktop and phone visual check, including keyboard-only use and a reload with a draft.

## Verification

- [ ] The spec delta validates: `openspec validate <change-id>`.
- [ ] Tests named in the proposal pass, or the proposal states why the check is a human visual check.
- [ ] `docs/product/KANBAN.md` is updated when the slice ships.
