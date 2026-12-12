# Spec — card-library (delta)

## ADDED Requirements

### Requirement: Card type badge carries an icon

`FeedCard` SHALL show an icon in the type badge, before the label: lightbulb
for `insight`, checklist for `practice`, loop for `habit`, pen for `reflect`,
and a question mark for `question`. The icon SHALL inherit the badge text color
and MUST be hidden from assistive technology, because the label names the type.
An unknown type SHALL render the label alone.

#### Scenario: Insight card

- **WHEN** an `insight` card renders
- **THEN** its badge shows a lightbulb and the label "Insight"

#### Scenario: Every type has its glyph

- **WHEN** cards of all five types render
- **THEN** each badge holds exactly one icon, and the five icons differ

#### Scenario: Hidden from screen readers

- **WHEN** a card badge is read by a screen reader
- **THEN** it announces only the type label, not the icon

#### Scenario: Unknown type

- **WHEN** `FeedCard` receives a type outside the five
- **THEN** the badge shows the raw type text and no icon
