# Spec Delta — card-reactions

## ADDED Requirements

### Requirement: Cards and coach replies carry one reaction from a fixed set

The system SHALL store at most one reaction per card and one per coach
reply, drawn from like, love, surprise, think, sad, and dislike. An unknown
value SHALL be rejected.

#### Scenario: Choose a reaction
- **WHEN** the user picks love on a card
- **THEN** the card stores love and shows love as the chosen reaction

#### Scenario: Replace a reaction
- **WHEN** the card already has like and the user picks think
- **THEN** the stored value becomes think; both are not kept

#### Scenario: Unknown value
- **WHEN** a client sends 'angry'
- **THEN** the server rejects the request and the stored value is unchanged

### Requirement: The reaction control is usable with a pointer and a keyboard

The reaction palette SHALL open on hover or tap, close on Escape or an
outside tap, and expose each reaction with an accessible name.

#### Scenario: Keyboard
- **WHEN** the reaction control has focus and the user presses Enter
- **THEN** the palette opens and arrow keys move between reactions

#### Scenario: Outside tap
- **WHEN** the palette is open and the user taps elsewhere
- **THEN** the palette closes without changing the reaction
