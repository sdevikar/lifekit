# ingest-integrity Specification

## Purpose

Re-ingesting a book or editing its structure is safe, and stored items never
point at missing or stale sections.

## Requirements

### Requirement: Structure re-ingest preserves items by default

`lifekit ingest --book <id> --from structure` SHALL abort with a non-zero exit
and a message when the book has items, and MUST leave items, passages, and
sections unchanged. With `--replace`, it SHALL delete that book's items first,
then its passages and sections, and rebuild them in one transaction.

#### Scenario: Abort when items exist
- **WHEN** book `dyl` has item rows and the user runs `--from structure` without `--replace`
- **THEN** the command exits non-zero, names the item count, and the row counts for items, passages, and sections are unchanged

#### Scenario: Replace explicitly
- **WHEN** the user runs `--from structure --replace` for book `dyl`
- **THEN** the book's items are deleted before its passages and sections, the structure is rebuilt, and the command exits 0

### Requirement: Passage search index survives delete and update

Deleting or updating a `passages` row SHALL also remove or replace the matching
`passages_fts` row and MUST NOT raise an FTS error. Inserting a passage SHALL
make it searchable. The same SHALL hold for `book_chunks`.

#### Scenario: Delete a passage
- **WHEN** a passage is deleted
- **THEN** the statement succeeds and its text is no longer returned by `passages_fts`

#### Scenario: Update a passage
- **WHEN** a passage's text changes
- **THEN** the old text is gone from `passages_fts` and the new text is searchable

### Requirement: Section references are enforced on insert

An insert into `items` or `passages` whose `(book_id, section_idx)` has no
matching `sections` row SHALL fail with an error that names the missing book and
index. Existing rows MUST NOT be rewritten.

#### Scenario: Orphan item rejected
- **WHEN** an item is inserted with book `dyl` and section index `99` while no such section exists
- **THEN** the insert fails and no item row is added

#### Scenario: Valid reference accepted
- **WHEN** an item is inserted with a `(book_id, section_idx)` that exists
- **THEN** the insert succeeds

### Requirement: Existing databases are migrated in place

Applying the change to an existing database SHALL add or replace triggers and
indexes only. It MUST NOT rebuild `sections`, `passages`, `items`, or
`book_chunks`, and row counts and ids MUST be unchanged.

#### Scenario: Migrate a populated database
- **WHEN** `init_db` runs on a database that already has books, sections, passages, and items
- **THEN** the same row counts and ids are present afterwards and the triggers are the new definitions
