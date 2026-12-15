# Spec Delta — coach-timing-notifications

## ADDED Requirements

### Requirement: The coach reply starts after a short natural pause

The visible start of a reply SHALL be delayed by a randomized interval
within the agreed range, and the delay SHALL NOT add to the model's own
latency beyond the range.

#### Scenario: Quick model
- **WHEN** the reply is ready in 300 ms
- **THEN** the dots run for the randomized delay, then text streams

#### Scenario: Slow model
- **WHEN** the reply takes longer than the delay
- **THEN** text starts as soon as it is ready, with no extra wait

### Requirement: A reply on an unseen card can notify the user

With permission granted, a reply for a card not currently visible SHALL
produce one local notification; activating it SHALL open the app at that card
and clear its unread mark.

#### Scenario: Background
- **WHEN** a reply arrives while the app is in another tab
- **THEN** one notification names the card and the card shows an unread mark

#### Scenario: Open it
- **WHEN** the user activates the notification
- **THEN** the app opens, scrolls to the card, focuses its thread, and clears the unread mark

#### Scenario: Refused
- **WHEN** the user denies permission
- **THEN** no notification is shown and the app does not ask again
