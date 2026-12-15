# Spec Delta — coach-voice

## ADDED Requirements

### Requirement: The user has one local profile

The app SHALL store one local profile with a display name and optional
goal and reply-length preference, and SHALL NOT send it anywhere off the
machine.

#### Scenario: Edit the profile
- **WHEN** the user sets a display name and a one-line goal
- **THEN** the values are stored locally and returned on the next launch

#### Scenario: No cloud
- **WHEN** the profile is saved
- **THEN** no network request leaves the workstation

### Requirement: Coach voice is chosen, not inferred

The coach reply SHALL use the selected voice preset (warm, direct,
socratic, or match-book) for new replies; an unknown value SHALL fall back to
warm. Existing messages SHALL NOT change.

#### Scenario: Switch voice
- **WHEN** the user picks direct
- **THEN** the next reply follows the direct instruction and older replies are unchanged

#### Scenario: Match the book
- **WHEN** the user picks match-book and the card has a book excerpt
- **THEN** the reply prompt includes the excerpt and its tone instruction

#### Scenario: Unknown voice
- **WHEN** a client sends an unknown value
- **THEN** the server stores and uses warm
