# Spec Delta — comment-thread

## ADDED Requirements

### Requirement: The user's message is labelled in the thread

A user message in a card thread SHALL show the label "You", in the same
style as the coach label, and the stored message role SHALL remain `user`.

#### Scenario: User message
- **WHEN** the thread shows a message with role `user`
- **THEN** the message is labelled 'You' above its prose

#### Scenario: Coach message
- **WHEN** the thread shows a message with role `coach`
- **THEN** the message keeps its "Coach" label
