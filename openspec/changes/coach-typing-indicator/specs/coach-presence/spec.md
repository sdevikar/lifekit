# Spec Delta — coach-presence

## ADDED Requirements

### Requirement: A pending coach reply shows typing dots

The comment thread SHALL show three animated dots while a coach reply is
pending, in place of any text. The dots SHALL stop when reply text arrives.

#### Scenario: Reply pending
- **WHEN** the coach reply slot exists and its text is empty
- **THEN** three dots animate in sequence in the reply slot

#### Scenario: Reply starts
- **WHEN** the first token of the reply arrives
- **THEN** the dots are removed and streamed text is shown

### Requirement: Typing dots respect reduced motion and screen readers

The dots SHALL be static under `prefers-reduced-motion: reduce`, and a
status text SHALL announce that the coach is thinking.

#### Scenario: Reduced motion
- **WHEN** the system asks for reduced motion
- **THEN** the three dots are shown without animation, with the status text visible

#### Scenario: Status for assistive tech
- **WHEN** a reply is pending
- **THEN** the status region reads 'Coach is thinking'
