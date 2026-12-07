# Spec Delta — item-quality

## ADDED Requirements

### Requirement: A repeated idea is stored once per book

When the same `card_type` and content appear more than once in a book, only the
earliest item (lowest `section_idx`, then lowest `position`) SHALL stay `kept`.
Every later copy SHALL be `merged` and SHALL point at the kept row through
`merged_into`. Near-identical copies of the same type SHALL be merged under the
same rule. The check MUST NOT call a model, and it MUST NOT change `item_key`.

#### Scenario: The same idea in two chapters
- **WHEN** a book states one insight in Chapter 2 and again in Chapter 7 with a different quote
- **THEN** the Chapter 2 row is `kept`, the Chapter 7 row is `merged`, and its `merged_into` is the Chapter 2 row id

#### Scenario: Identical quote in two chapters
- **WHEN** two kept rows have the same `card_type` and a quote that normalizes identically
- **THEN** one row is `kept` and the other is `merged`, even on a fresh run

#### Scenario: Different ideas are not merged
- **WHEN** two insight rows share some words but their content differs
- **THEN** both stay `kept`

### Requirement: An item without clear content is not stored as kept

An item whose content is empty or a placeholder SHALL be stored as
`rejected_invalid` with a reason that starts with `unclear content`. The
per-type minimums are: insight body ≥ 20 words and `why_it_matters` ≥ 8 words;
practice purpose ≥ 10 words and at least one step of ≥ 4 words; habit behavior
and `how_to_start` ≥ 6 words with a daily or weekly cadence; reflect prompt ≥ 8
words.

#### Scenario: A placeholder practice is rejected
- **WHEN** a practice candidate has purpose `"None"` and no steps
- **THEN** no kept row and no card result, and the stored reason starts with `unclear content`

#### Scenario: A real practice is kept
- **WHEN** a practice candidate states a concrete purpose and at least one usable step
- **THEN** it stays `kept` and can become a card

### Requirement: The usefulness review shows the content the card shows

The labeler SHALL print the type's content fields, not a `summary` field that
only insights have.

#### Scenario: Label a practice item
- **WHEN** the user labels a practice item
- **THEN** the screen shows the title, the purpose, the numbered steps, and the quote, and never prints `None` for a missing summary
