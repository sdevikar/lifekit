# Spec Delta — android-client

## ADDED Requirements

### Requirement: The Android client shows the same feed as the web app

The chosen Android client SHALL render the v1 feed, card threads,
reactions, and coach replies against the workstation API, with no second
database.

#### Scenario: Reachable
- **WHEN** the phone is on the tailnet and the workstation is up
- **THEN** the client shows the feed and a comment round-trips to the coach

#### Scenario: Unreachable
- **WHEN** the workstation is down or off-tailnet
- **THEN** the client shows a clear unreachable state and no stale private content

### Requirement: The rename is decided before it is applied

A rename SHALL be recorded as a product decision listing what changes,
what keeps a compatibility shim, and what breaks, before any package or path is
renamed.

#### Scenario: Decision recorded
- **WHEN** the human approves a target name
- **THEN** ROADMAP holds the name, the migration list, and the date

#### Scenario: Old command
- **WHEN** the CLI is renamed
- **THEN** the old entry point either keeps working through a shim or is documented as removed
