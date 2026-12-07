# Design — item-quality-guards

## Context

- `item_key = sha1(book_id | card_type | normalized quote)` (`items/stage.py`).
  The exact-key guard merges items whose quote normalizes identically.
- `consolidate_book` calls the model once per card type across the book, with
  lines of `[n] type | title | summary[:200]`. It never sends the quote or the
  full content, and it runs in chunks of 150 for insights.
- The reviewed `dyl` run predates the exact-key guard: 103 kept rows share an
  `item_key`, and one title repeats 13 times across sections. A fresh run will
  merge the identical-quote cases but not a paraphrased repeat.
- `validate_card` (card-types-v1) checks that the type's required fields exist.
  It cannot tell a real purpose from a placeholder.
- The labeler (`lifekit/evals/usefulness.py`) prints
  `content.get("summary")`, which only insight items have.

## Goals / Non-Goals

**Goals:**
- One kept item per idea per book, regardless of which chapter repeats it.
- No card from empty, placeholder, or generic content.
- A review screen that shows the same words a card shows.

**Non-Goals:**
- No change to `item_key`, card ids, or the quotes.
- No model call for dedupe.
- No re-extraction of existing books.
- No change to the extraction prompt in this change.

## Decisions

### D1. Deterministic dedupe after book consolidation, before the judge

Order in `run_items_stage`: exact-key guard → `consolidate_book` → **dedupe**
→ judge. Before the judge because a duplicate would get the same verdict and
costs a judge slot for nothing.

Fingerprint:

```text
fp = sha1(card_type | normalize(title) | normalize(json.dumps(content, sort_keys=True)))
normalize(s) = re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
```

For each fingerprint with more than one `kept` row, keep the row with the
lowest `(section_idx, position)` — the earliest place the book says it. Every
later row becomes `merged` and gets `merged_into_key` = the kept row's
`item_key`, so the existing insert/link step fills `merged_into`.

`item_key` is not recomputed. Two different ideas never share a fingerprint
because the card type and the full content are part of it.

### D2. One conservative near-duplicate pass

Exact fingerprints miss a paraphrase ("I'm stuck" vs "I feel stuck"). After D1,
compare kept items of the same `card_type` whose token sets (title + content
words, stopwords removed) have Jaccard similarity ≥ 0.9 and at least 12 tokens.
Keep the earlier one, merge the later one the same way.

- Threshold is high on purpose: a wrong merge hides a real idea, which is worse
  than showing a near-repeat.
- Load: one book, a few thousand kept items, offline; an O(n²) comparison
  within a card type is fine. If a book ever exceeds ~10k kept items, bucket by
  a shared token first.
- No model call, so the result is testable and repeatable.

### D3. Clarity guard per type

Run after `validate_card` passes, before the item is appended. On failure set
status `rejected_invalid` and `reason = "unclear content: <why>"`.

| Type | Rejected when |
|------|---------------|
| insight | body has < 20 words, or `why_it_matters` has < 8 words |
| practice | `purpose` has < 10 words or matches a placeholder (`none`, `see the exercise`, `the exercise below`), or `steps` is empty / every step has < 4 words |
| habit | `behavior` has < 6 words, cadence is not daily/weekly, or `how_to_start` has < 6 words |
| reflect | `prompt` has < 8 words or matches a placeholder |
| question | not extracted in this stage; unchanged |

The thresholds are deliberately low: they catch blanks and placeholders, not
short but real content. A real card can be terse.

### D4. Labeler shows the card's fields

`label_items` prints a type-specific block instead of `summary`:

| Type | Lines |
|------|-------|
| insight | title, body, why it matters, quote |
| practice | title, purpose, numbered steps, quote |
| habit | title, behavior, cadence, how to start, quote |
| reflect | title, prompt, quote |

The `None` line disappears. Tests assert the practice block contains the
purpose and the first step.

### D5. What stays out

- No change to `CONSOLIDATE_SYSTEM`. Removing the model pass is not part of
  this change; if D1/D2 make it redundant, a later change can delete it.
- No change to the extraction prompt. Asking the model for a "group id" is a
  separate decision (see `card-deck-aggregation`).

## Risks / Trade-offs

- [D2 merges two genuinely different ideas] → threshold 0.9 with 12 tokens;
  the test set includes a pair that must stay separate.
- [The kept copy is judged `rejected_not_useful` after its duplicates were
  merged] → same content gets the same verdict; the merged copies would have
  been rejected too. No loss.
- [Thresholds reject a terse but real card] → thresholds target blanks and
  placeholders; the reason string makes a false rejection visible in the run
  stats.
- [Old rows keep their duplicates] → expected; the guards run on the next items
  run, and no re-extraction is forced here.

## Migration Plan

No database change. A fresh items run applies the guards. The reviewed `dyl`
database keeps its current rows until that run.
