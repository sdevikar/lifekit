# Spec Delta

## Purpose

Verify each item's quote against the book and store enough citation data to
show exactly where it came from.

## ADDED Requirements

### Requirement: Ground a quote against its whole section

Quote grounding SHALL check the normalized quote against every passage of the
item's section, in reading order. A quote found across a window boundary but
present in the section MUST be accepted. A quote absent from the section MUST
get status `rejected_ungrounded`.

#### Scenario: Quote across a window boundary
- **WHEN** a quote starts in the last passage of window 1 and ends in the first passage of window 2, and both passages belong to the same section
- **THEN** the item is grounded

#### Scenario: Quote spanning three passages
- **WHEN** a quote spans passages 4, 5, and 6 of a section
- **THEN** the item is grounded and its start passage is 4 and its end passage is 6

#### Scenario: Invented quote
- **WHEN** the model returns a quote that appears nowhere in the section
- **THEN** the item has status `rejected_ungrounded`

### Requirement: Store the citation span

A grounded item SHALL store its start passage id, end passage id, and the start
and end offsets of the quote in the section's normalized text. The offsets MUST
identify the same span when re-read.

#### Scenario: Citation offsets round-trip
- **WHEN** a grounded item is read back
- **THEN** slicing the section's normalized text from `quote_char_start` to `quote_char_end` equals the normalized quote

### Requirement: Old items remain valid

Adding citation fields SHALL NOT require re-extraction. Item rows created before
the change MUST keep their values and have NULL in the new fields.

#### Scenario: Existing database
- **WHEN** the new fields are added to a database with existing items
- **THEN** every item keeps its `passage_id`, quote, and status, and the new fields are NULL
