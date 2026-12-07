---
branch: main
head: 376d75db583185b09c1f110a6d8edae2022f0b7a
base: main
pr:
status: in-progress
next: Implement correction loop in _coach_reply (validate OpenUI Lang, retry once on parse error)
---

# Handoff — OpenUI hybrid chat

## Goal

Adopt OpenUI as a hybrid renderer for the chat surface (and later exercise
surfaces) while keeping the existing Next.js shell. Fix the UX bugs that
blocked dogfooding (message persistence, reactive updates, rendering quirks).

## Done

- Frontend: `MessageList` renders coach replies via OpenUI `<Renderer>` with a
  minimal custom library (`frontend/src/lib/openui.tsx`: Card + TextContent +
  BarChart/LineChart/PieChart/RadarChart). Legacy markdown messages still
  render as markdown. (`6c61732`)
- Backend: `_coach_reply` prepends the generated OpenUI system prompt
  (`lifekit/serve/openui_prompt.py`, 3.4k chars). (`6c61732`)
- User message persisted before LLM call (survives tab switches). (`6c61732`)
- MasterComposer text sent as first chat message (no more "lost first message").
  (`6c61732`)
- Pending bouncing-dots indicator shows while awaiting reply, including after
  remount. (`6c61732`)
- Stop/interrupt button on send. (`6c61732`)
- TextContent unescapes `\n` and uses remark-breaks for line breaks. (`6c61732`)
- Deploy scripts (`deploy_local.sh`, `lifekit/ui/serve.py`) auto-restart the
  feed API instead of dying. (`6c61732`)
- Charts added to the library so the coach can emit diagrams. (`376d75d`)
- Openspec proposals: `openui-hybrid-chat`, `openui-system-prompt`,
  `openui-exercise-surfaces`. (`6c61732`)

## Not done

- Correction loop in `_coach_reply` (validate OpenUI Lang, retry once). Proposed
  but not implemented.
- Exercise surfaces (ticket 02) — grilling not done; proposal exists.
- Design-token mapping from `--lk-*` to OpenUI component styles (follow-up).
- Coach-tool rendering in chat (deferred).
- Streaming (deferred).

## Decisions and assumptions

| Decision | Reason |
|---|---|
| Hybrid, not full redo | OpenUI is a widget renderer that drops into the existing shell; full redo buys nothing |
| Minimal custom library (Card + TextContent + 4 charts) | Built-in `openuiChatLibrary`'s 53k prompt starves context on local models; OpenUI says "limit library size" |
| No markdown fallback for new output | One rendering path; legacy messages handled as data, not code path |
| Assume local model emits valid OpenUI Lang | Avoided a research ticket; if it breaks, fix prompt/model |
| Persist user message before LLM call | Survives tab switches/remounts; deleted on LLM failure to avoid dangling turns |
| MasterComposer text → first chat message | User's "lost first message" was the composer text becoming a title only |

## Open questions

- Does the local model reliably emit valid OpenUI Lang, or does it need the
  correction loop? (Observed parse errors in console: `parser/parse-failed`,
  `parser/excess-args`.)
- Exercise surfaces: exact component list per type, and whether the backend
  generates exercise UI as OpenUI Lang or the frontend maps type → component.

## Next steps

1. Implement correction loop in `_coach_reply` (validate OpenUI Lang, retry
   once on parse error).
2. Grill ticket 02 (exercise surfaces) and finalize that proposal.
3. Map `--lk-*` tokens onto OpenUI components (follow-up slice).
4. Wire `onError` in `<Renderer>` to surface parse errors to the user.

## Artifacts

- Wayfinder map: `.scratch/openui-hybrid/map.md`
- Tickets: `.scratch/openui-hybrid/issues/0{1,2,3}-*.md`
- Proposals: `openspec/changes/openui-{hybrid-chat,system-prompt,exercise-surfaces}/proposal.md`
- Commits: `6c61732`, `376d75d`

## Suggested skills

- `grilling` + `domain-modeling` — for ticket 02 (exercise surfaces).
- `systematic-debugging` — if parse errors recur after the correction loop.
- `verification-before-completion` — before claiming any fix is done.

## How to check the state

- `git log --oneline main~3..main`
- `git status`
- `cd frontend && npx next build`
- `uv run pytest tests/ -v`
- `./deploy_local.sh` (or `lifekit ui`)