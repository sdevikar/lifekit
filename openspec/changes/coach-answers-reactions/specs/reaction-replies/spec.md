# Spec Delta — reaction-replies

## ADDED Requirements

### Requirement: A reaction can start one coach reply

A reaction in the agreed trigger set SHALL cause at most one coach message
per card in the throttle window. The reaction SHALL be stored even when the
model call fails.

#### Scenario: Dislike on a card
- **WHEN** the user reacts dislike and the card has had no reaction reply in 24 hours
- **THEN** the thread gains one short coach message and the dislike is stored

#### Scenario: Repeated taps
- **WHEN** the user changes dislike to think and back within the window
- **THEN** no second reaction-triggered reply is added

#### Scenario: Model off
- **WHEN** the reaction is in the trigger set and the model call fails
- **THEN** the reaction stays and no error is shown in the thread
