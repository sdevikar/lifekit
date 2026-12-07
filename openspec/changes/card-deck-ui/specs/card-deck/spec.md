# Spec Delta — card-deck

## ADDED Requirements

### Requirement: Consecutive cards with the same deck id render as one stack

The feed SHALL render a run of consecutive cards that share a non-null
`deck_id` as one stack, showing one card at a time. A card without a `deck_id`,
or a group that is not consecutive in position order, SHALL render as a plain
card.

#### Scenario: A three-card deck
- **WHEN** three consecutive cards share `deck_id = "d1"`
- **THEN** the feed shows one stack with the first card on top and a counter reading "1 of 3"

#### Scenario: A plain card
- **WHEN** a card has `deck_id = null`
- **THEN** it renders exactly as it does today

#### Scenario: A non-consecutive group
- **WHEN** two cards share a `deck_id` but another card sits between them in position order
- **THEN** both render as plain cards

### Requirement: Every card in a stack is reachable

The user SHALL be able to move to the next and previous card in a stack with a
horizontal swipe or drag, the left and right arrow keys, and visible buttons
with accessible names. A counter SHALL say which card is shown, and moving
SHALL NOT require a network request.

#### Scenario: Flip forward
- **WHEN** the user swipes left on card 1 of 3
- **THEN** card 2 is shown, the counter reads "2 of 3", and focus moves to the new card

#### Scenario: Keyboard
- **WHEN** the stack has focus and the user presses the right arrow key
- **THEN** the next card is shown

#### Scenario: Reduced motion
- **WHEN** the system asks for reduced motion
- **THEN** a flip changes cards with no animation

### Requirement: The last card owns the response

The last card of a stack SHALL show an interaction prompt that opens the
comment box. The stack's reaction and comment thread SHALL attach to that last
card. Earlier cards in the stack SHALL show no reaction bar and no comment box.

#### Scenario: Respond on the last card
- **WHEN** the user is on the last card of a stack
- **THEN** a prompt invites a response and focusing it opens the comment box, with one like/dislike for the stack

#### Scenario: Read an earlier card
- **WHEN** the user is on card 1 of 3
- **THEN** the card is readable in full, with no reaction bar and no comment box

### Requirement: Paging never splits a stack

A feed page SHALL include every card of a stack that it starts, even when that
exceeds the page size. `next_cursor` SHALL be the position after the last
returned card.

#### Scenario: Stack at a page boundary
- **WHEN** a 20-card page ends in the middle of a three-card stack
- **THEN** all three cards are returned and `next_cursor` points after the stack

### Requirement: A stack shows one reaction and one thread

The reaction control and the comment thread SHALL attach to the last card of
the stack, so a stack produces one reaction state and one conversation.

#### Scenario: One reaction for the stack
- **WHEN** the user likes a stack
- **THEN** the like is stored on the stack's last card and shown on the stack, and the earlier cards show no separate reaction
