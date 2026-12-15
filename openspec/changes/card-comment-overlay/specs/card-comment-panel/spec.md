# Spec Delta — card-comment-panel

## ADDED Requirements

### Requirement: The thread opens over the card

A card SHALL expose a comment control with its thread count. Activating
it SHALL open a panel with the card and the full thread over the feed;
Escape, a close control, or an outside tap SHALL close it and restore focus.

#### Scenario: Open
- **WHEN** the user activates the comment control on a card
- **THEN** a panel opens with that card and its thread, and focus moves into the panel

#### Scenario: Close
- **WHEN** the panel is open and the user presses Escape
- **THEN** the panel closes, the feed scroll position is unchanged, and focus returns to the comment control

### Requirement: A typed draft survives closing and reload

Text entered in the panel composer SHALL persist per card after the panel
closes and after a page reload, until it is sent.

#### Scenario: Close and reopen
- **WHEN** the user types 'step 2 felt' and closes the panel
- **THEN** reopening the same card shows 'step 2 felt' in the composer

#### Scenario: Reload
- **WHEN** the user types a draft and reloads the page
- **THEN** opening that card shows the same draft

#### Scenario: Send
- **WHEN** the user sends the draft
- **THEN** the draft is cleared for that card and the message appears in the thread
