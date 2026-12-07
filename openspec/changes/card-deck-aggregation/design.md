# Design — card-deck-aggregation

## Context

- One kept item becomes one card (card-generation). An "idea that spans several
  cards" can therefore mean either one item split into several cards, or
  several related items shown together.
- Items carry `card_type`, `section_idx`, `passage_id`, `position`, `title`,
  `quote`, and content.
- The book repeats itself across chapters (see `item-quality-guards`), so
  grouping by text alone can join a repeat with its original.
- A deck must have a stable `deck_id` across runs (A28), consecutive members in
  position order, and a last card that is an action card (card-deck-ui D3/D6).

## Goals / Non-Goals

**Goals:**
- A rule a human agrees with on a sample, before any card carries a deck id.
- Deterministic and testable, so a re-run produces the same decks.
- No extra model calls if a deterministic rule covers the data.

**Non-Goals:**
- No UI (card-deck-ui), no schema change, no generation code.
- No grouping across books.
- No reordering of the feed.

## Candidate rules

| Rule | What it groups | Pros | Cons |
|------|----------------|------|------|
| A. Author's sequence | Items the book numbers or labels as one sequence ("Step 1", "Exercise 3", "part 1 of 3"), detected from the quote or title | Meaningful and cheap to test; matches a multi-part exercise | Detection is fuzzy; many steps already fit one card |
| B. Same passage | Kept items whose quotes come from one passage | Exact location, fully deterministic | A passage often holds unrelated ideas; weak semantics |
| C. Same section | Kept items in one top-level section | Cheap; matches reading context | A chapter has many items; a deck would be huge and mixed |
| D. Model groups at extraction | The extraction call also returns a group id per item (or "part i of n") | Semantic; can catch one idea spanning cards; one place to validate | Prompt change plus a re-extraction; the model may over-group; nondeterministic between runs |
| E. Model groups after extraction | One extra call per section groups kept items | Semantic; no extraction change | Extra calls; another failure path; harder to test |
| F. Author cross-reference | Items whose quote points at another exercise or page ("see p. 120") | High precision when present | Rare; matching the target is work |

Rule C is clearly too broad; B and F give little coverage. A and D are the real
candidates: A is deterministic, D is semantic.

## Decision criteria, in order

1. **Correctness.** A wrong deck is worse than no deck; sampled precision must
   be ≥ 0.9.
2. **Determinism.** The same book and items produce the same decks.
3. **Cost.** Prefer zero extra model calls.
4. **Coverage.** How many decks, and their sizes; a rule that produces almost
   none is not worth the UI.
5. **Stability.** `deck_id` survives a re-run and a merged/rejected member.

## What the decision must fix

- The rule, and whether a deck is one split item or several grouped items.
- Minimum and maximum size (a two-card deck must be worth the flip).
- Mixed card types allowed or not.
- Which card is the interaction card, and that it is an action card.
- `deck_id` derivation (proposal: UUIDv5 of the governing item's `item_key`).
- What happens when a member is later merged or rejected (deck shrinks to one
  card → plain card; the governing item gone → deck dissolves).

## Evaluation method

1. Export `dyl` kept items (type, title, section, position, quote) to
   `/tmp/opencode`.
2. Build one throwaway script per candidate (A, B, F; add D only if A fails).
3. Print the proposed decks; sample 20 proposals and have the human mark "same
   idea / not".
4. Record precision, deck count, and size distribution in the research note.
5. Choose, write D16, and update card-generation.

## Open questions

1. Is the user's "idea that must span across multiple cards" one item split
   into several cards, or several items shown together? The answer decides
   whether rule D belongs in the extraction prompt.
2. Should a deck mix card types (an insight then its practice)?
3. What is the smallest deck worth flipping, and the largest before it becomes
   a chore?
4. Should the user be able to collapse a deck or dismiss it? (Out of scope for
   v1 unless dogfood asks.)
