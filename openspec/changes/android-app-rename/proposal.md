# Proposal — android-app-rename

**Bucket:** v5 — after dogfood.
**Status:** Draft 2026-12-14 — the human has not approved this proposal.

## Why

The feed already runs on the phone through the workstation's tailnet
address, but it is a browser page with no installable client. The wishlist
(2026-12-14, item 9) asks for an Android app and a project rename. Both are
decisions before they are code: the app shell changes how the client talks to
the local API, and the rename touches the CLI, the package, the database path,
and the docs.

## What Changes

- Decide and record: native Android, Expo/React Native, Capacitor or Tauri
  wrapping the existing Next.js UI, or an installable PWA first (the cheapest
  step that answers whether a store app is needed).
- Decide and record the new name, plus the migration: what keeps working under
  the old `lifekit` name (CLI command, Python package, `~/.lifekit`, repo) and
  what is renamed with a shim or a documented break.
- Build the chosen client against the existing feed API over Tailscale; the
  workstation stays the only server and the only database.
- Reuse the v1 feed, comments, reactions, and the v4 notification deep link.
- The app requires the tailnet; without it, it shows a clear "workstation not
  reachable" state and does not cache private content beyond the current
  session.

## Not in this change

- No cloud backend, accounts, sync, or multi-device conflict handling.
- No offline reading or write queue in the first version.
- No Play Store release decision until the shell and name are chosen.

## Capabilities

### New Capabilities

- `android-client`: see `specs/android-client/spec.md`.

### Modified Capabilities

- `card-feed`, `card-comments`, `card-reactions` (client parity), and the
  v4 notification path.

## Impact

- New app workspace or wrapper config; build and signing notes.
- Rename plan across `pyproject.toml`, the `lifekit` CLI entry point, DB path,
  docs, and repository description, with a compatibility shim where cheap.
- Tests: client smoke tests against a local feed; a reachability test for the
  offline state. Human check on a real phone.
- Depends on: v1 merged, dogfood done, v4 notifications decided.
- Requires the `.agents/intent.md` stage-table change for v5 (explicit human
  approval; exact diff proposed with this change).
