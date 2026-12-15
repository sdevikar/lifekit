# Spec Delta — card-media

## ADDED Requirements

### Requirement: A card can show one local image or GIF

A card SHALL be able to reference one local image asset with alt text and
an optional caption, and the feed SHALL render it above or below the card text
as its layout declares.

#### Scenario: Image card
- **WHEN** a card references an existing local image with alt text
- **THEN** the card renders the image and its caption, and the alt text is exposed to assistive tech

#### Scenario: Missing asset
- **WHEN** the referenced file is absent
- **THEN** the card still renders, with its caption and a quiet placeholder, and no error is raised

### Requirement: Media is served safely

The asset route SHALL serve only files inside the configured asset
directory, only allowed types and sizes, and SHALL refuse paths outside it.

#### Scenario: Traversal
- **WHEN** a request asks for `../lifekit.db`
- **THEN** the server refuses it and serves no file

#### Scenario: Disallowed type
- **WHEN** a manifest names a file type outside the allow list
- **THEN** ingest rejects that media and keeps the card text
