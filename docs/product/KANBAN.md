# LifeKit Kanban

The single living tracker for the product: what exists, what's in flight, what's
broken, what's next. Whoever merges a change updates this file in the same
commit. The binding vision is [`.agents/intent.md`](../../.agents/intent.md).
The stages and the reason for each decision are in [`ROADMAP.md`](ROADMAP.md).
The assumption log (IDs + revisit triggers) is
[`ASSUMPTIONS.md`](ASSUMPTIONS.md).

## How to use this file

| Section | Put here |
|---------|----------|
| Current state | The capability view — one row per area, its status today (shipped / placeholder / proposed). No history. |
| Now / In progress | Work actively being done this cycle. |
| Upcoming | Draft proposals in build order. The human approves each one when they pick it up. |
| Deferred / Future | Known but not scheduled. Parked stage items live in `ROADMAP.md`. |
| Known issues | Defects and spec-vs-reality notes, stable IDs (`D…`, `H…`, `P…`). |
| Future ideas | Unapproved feature ideas (`F…`). |
| Done | Shipped slices, newest first, with the archive link. |
| Open questions | Undecided design questions. |
| Locked assumptions | Step 0 canonical text (also summarised in `ASSUMPTIONS.md`). |

The human approves; the agent never self-approves. Nothing is silently
dropped: a retired proposal moves to `openspec/archives/` with a reason and a
date in [`openspec/archives/README.md`](../../openspec/archives/README.md).

## Current state

Stage **v1** (`ROADMAP.md`) is code-complete: one book as a feed of cards,
with a comment thread under each card, coach replies, and reactions. Slices
0–6 are on `roadmap-v1` and are not merged to `main` yet. Three v1 polish
drafts and three browser checks remain before v1 counts as done and dogfood
starts (see Now). The State column names the slice that landed each row.

| Area | State |
|------|-------|
| Book pipeline (splitter → extraction → reduce → validation) | ✅ Shipped. Slices 2–4: the pipeline is `structure → items → cards`. |
| Coach tools (`list` / `get` / `log completion` / `next` + search, due, ideas, progress) | ✅ Shipped in `lifekit/coach.py` and registered as MCP tools in `lifekit/mcp/server.py` |
| Multi-book registry | ✅ Shipped |
| FSRS scheduling | ✅ Shipped |
| LLM provider config (Ollama default + OpenRouter, `lifekit config` CLI) | ✅ Shipped |
| Feed API (`lifekit.serve.server`, Flask, localhost `:8765`) | ✅ Shipped — `/api/feed`, card and reply reactions, comment threads with retry. The briefing, completions, and idea-signal routes are gone. |
| Feed UI (Next.js, `frontend/`) | ✅ Shipped — one column of cards, a thread per card, `/api/*` rewrites, `experimental.proxyTimeout` raised for slow local models. |
| Dark theme | ✅ Shipped 2026-09-29 — `light-dark()` tokens, `ThemeToggle`, pre-paint script |
| Sidebar, chat, and journal placeholder | ✅ Removed 2026-11-27 by slice 0 `feed-only-ui` (archived). The coach is back as card comments (slice 6). |
| UI design language overhaul | ✅ Shipped 2026-09-30 — every component on the `--lk-*` tokens, no colour literals. `DESIGN.md` now holds the rules. |
| Settings tab | ✅ Removed with the sidebar in slice 0. |
| `lifekit ui` serve command | ✅ Shipped — boots feed API + Next.js production, localhost only; always rebuilds the frontend |
| Full-book extraction eval (20-exercise ground truth) | ✅ Done — `qwen3.8:27b-q8_0` on home Ollama, 17/17 chapters, recall 19/20 (95%), conditional pass; `evals/step2-recall-qwen3.8-27b-q8_0/` |
| DYL product ingest (dogfood data) | ✅ Done — old PoC: 144 exercises, 875 key ideas, 142/144 grounded. The v1 items run (`qwen3.8:27b-q4_K_M`) produced 3,852 candidate rows / 547 kept; eval pending (D11, D12). |
| Phone access (workstation) | 📋 Changing — the v1 DB is `~/.lifekit/lifekit.db`; run `lifekit ui` and open the workstation's tailnet IP on port **3783**. Do **not** copy `dogfood/lifekit.db` over it (that is PoC data). The phone layout is one of the open browser checks. |
| Test suite | ✅ 196 collected tests (2026-12-13), 1 known fail (`test_split_dyl_pdf`, P2). Run with `PYTHONPATH=. uv run pytest tests/ -q`; if imports fail, run `uv sync`. See [`../arch/testing.md`](../arch/testing.md) |

## Now / In progress

- **v1 polish** — before dogfood. Drafts, not approved:
  `coach-typing-indicator` (typing dots), `reaction-set` (reactions replace
  like/dislike), `comment-author-labels` ("You" above the user's prose).
- **Dogfood** — next, after the v1 polish and the three open browser checks:
  `feed-v1` 2.3, `card-comments` 2.2 and 2.4.
- **`roadmap-v1` → `main`** — PR not opened yet.
- **Archive after merge:** `feed-v1`, `card-comments`, `card-type-icons`,
  `lemonade-provider`.
- **`quote-grounding-citations`** — decide whether the UI needs highlight
  offsets; not needed for dogfood.

## Upcoming

### v1 polish — after dogfood shows the need

Drafts from the 2026-12-06 usefulness review. Neither is needed for the first
working feed, so both wait for dogfood.

| Change | Covers | Status |
|--------|--------|--------|
| `card-deck-ui` | Stack related cards, flip through them, last card asks for a response | Draft 2026-12-06 — after dogfood |
| `card-deck-aggregation` | Decide what makes a deck (no code) | Draft 2026-12-06 — blocks real `deck_id` generation |

### v1 hardening — items and ingest

Small fixes found while reviewing the slice-3 run. None requires re-extraction
or a table rebuild; the existing `dyl` database is preserved.

| Change | Covers | Status |
|--------|--------|--------|
| `fix-item-duplication` | One stored row per candidate; correct `merged_into`; exact-key guard | **Approved 2026-12-04** |
| `item-extraction-prompt-alignment` | Prompt states the required content fields (`why_it_matters`, 80-word body, cadence, reflect prompt) | **Approved 2026-12-04** |
| `ingest-integrity` | FTS delete/update triggers, safe structure re-ingest, section references | **Archived 2026-12-12** — abort by default, `--replace` to proceed |
| `item-quality-guards` | One kept row per repeated idea; clear-content guard; labeler shows the card's fields | Draft 2026-12-06 — from the usefulness review; applies on the next items run |
| `quote-grounding-citations` | Section-wide grounding; end passage and quote offsets | Draft — deferred until after the gate |

Every card carries its source as structured data: `book_id` → `books.title`,
`section_idx` → the section title, `passage_id`, and the quote. The card shows
the book title and chapter in its `SourceLabel`, and the coach gets the same
block as ready-made context when replying on a card. `quote-grounding-citations`
is only needed to add *where inside the chapter* (highlight offsets), not for
the title.

### v2 — social interaction (drafts, after dogfood)

| Change | Covers | Status |
|--------|--------|--------|
| `coach-answers-reactions` | The coach answers a reaction as well as a comment; trigger set and throttle decided first | Draft 2026-12-14 |
| `card-comment-overlay` | Comment icon; the card and its thread open over the feed; the typed draft persists | Draft 2026-12-14 |

## Deferred / Future

Stage items that wait for dogfood (spaced repetition, search, memory, multi-book,
the program layer `step-8…step-11`, and more) are in `ROADMAP.md` → Parked.

| Item | Reason |
|------|--------|
| Books tab | Single-book dogfood, no switching need yet. Add when book #2 exists. |
| v3–v5 wishlist drafts | `user-profile-coach-voice`, `rich-media-cards`, `coach-delay-notifications`, `android-app-rename`. See ROADMAP → Wishlist and the phase map. |

## Known issues

Defects and spec-vs-reality notes, with stable IDs. Nothing here is closed
silently — a fixed item keeps its row and gets a date.

### Defects

- **D3 — Cross-chapter merged quotes can never validate — MEDIUM — FIXED 2026-09-18.**
  Fixed in commit `13f9653`: `extra_quotes` now ground against the full book
  text, and `source_quote` still needs its own chapter
  (`tests/test_validator.py::test_validate_book_extra_quote_grounds_in_other_chapter`).
  The original report:
  Dedupe merges a duplicate's `source_quote` into the kept exercise's
  `extra_quotes`, but `validate_book` checks all quotes against the **kept**
  chapter's text only. A quote merged from another chapter always fails as
  "not verbatim", and it's unfixable from stored data: `dedupe_log` doesn't
  record the quote's origin chapter. Ref: `lifekit/validate/validator.py`,
  `lifekit/reduce/reducer.py` (dedupe_log insert). Suggested disposition: add
  `merged_chapter_title` to `dedupe_log` and validate extra quotes against their
  origin chapter text (Step 8 candidate).
- **D4 — Overlap fixed in item-extraction-v2 (window building with 1-passage overlap) — CLOSED.**
  The Step 2 proposal promises Chonkie `RecursiveChunker` *overlapping* sections
  for oversized chapters; the installed chunker's constructor has no overlap
  parameter, so sections are contiguous and an exercise spanning a boundary can
  be missed or split. Ref: `openspec/archives/step-2-extraction-map/proposal.md`,
  `lifekit/extract/extractor.py`. Suggested disposition: implement manual overlap
  (e.g. 500-char sliding window) or accept contiguous and note the deviation in
  `ASSUMPTIONS.md` A18.
- **D5 — `search_exercises` crashes on an empty book-id list — LOW — OPEN.**
  `search_exercises(db, q, book_ids=[])` builds `WHERE book_id IN ()` → SQLite
  syntax error (`sqlite3.OperationalError`). Ref: `lifekit/books/search.py`
  lines 26–35. Suggested disposition: return `[]` early when `book_ids` is
  empty; add a regression test.
- **D6 — `review_exercise` on a nonexistent exercise creates orphan rows — LOW — OPEN.**
  Unlike `log_completion`, `review_exercise` writes `fsrs_cards` + `completions`
  rows for any integer id; `scheduler._conn()` never sets `PRAGMA foreign_keys =
  ON` (per-connection pragma; `init_db`'s doesn't carry over), so no error is
  raised. Ref: `lifekit/schedule/scheduler.py`. Suggested disposition: verify
  the exercise exists (like `log_completion` does) or enable the FK pragma on
  scheduler connections; add regression test.
- **D7 — Step 3 proposal promised `page_start`/`page_end`; schema has neither — LOW — OPEN.**
  The proposal describes the exercises table with `page_start, page_end`; the
  implemented schema has `chapter_idx`/`chapter_title` instead, never recorded
  as a deviation. Ref: `openspec/archives/step-3-reduce-dedupe/proposal.md` line
  14. Suggested disposition: either add the columns (needs a chapter→page
  mapping from the splitter) or record the drift in `ASSUMPTIONS.md`. Matters if
  exercises ever need to link back to pages.
- **D8 — Chat was entirely broken end-to-end (model, retrieval, timeout) — HIGH — FIXED 2026-09-27.**
  Sending any chat message returned `INTERNAL SERVER ERROR`. Four independent
  defects stacked, each masking the next; all fixed with regression tests
  (`tests/test_feed_api.py::TestConversationMessages`).
  1. Default model did not exist (`qwen3.6:latest`) — the provider's 404
     propagated as an HTML 500. Local fix: `lifekit config set model
     qwen3.8:27b-q8_0`. Code default unchanged — see D9.
  2. FTS retrieval never ran — `_retrieve_passages` filtered on a `book_id`
     column `book_chunks_fts` doesn't have; a blanket `except
     sqlite3.OperationalError` swallowed it, silently degrading to "first N
     chunks in insertion order".
  3. No grounding data for the dogfood book — `book_chunks` is empty for `dyl`;
     retrieval now falls back to the `chapters` text.
  4. Proxy timeout — Next.js's rewrite proxy defaulted to 30 s; set
     `experimental.proxyTimeout` in `frontend/next.config.ts`.
- **D9 — Default model slug is still wrong — MEDIUM — FIXED 2026-12-04.**
  `DEFAULT_OLLAMA_MODEL` was `qwen3.6:latest`, a tag that does not exist
  anywhere; `.env.example` said `qwen3.8:27b-q8_0` (the model used for the
  2026-09-17 eval), and `ASSUMPTIONS.md` A5/A21 repeated `qwen3.6:latest`.
  Fixed: the user picked `qwen4:35b-a3b` as the local default; `config.py`
  (plus the live defaults in `extractor.py`, `judge.py`, `forge_plan.py`),
  `.env.example`, the LLM tests, and A5/A21/A22 updated in the same commit.
- **D10 — FTS delete/update triggers use the wrong command — LOW — FIXED 2026-12-05.**
  `book_chunks_fts` and `passages_fts` are normal contentful FTS5 tables
  (`fts5(text, content_rowid=id)` with no `content=`), so the `'delete'` command
  in the `_au`/`_ad` triggers was invalid. Every `DELETE`/`UPDATE` of a chunk or
  passage raised `SQL logic error`; this also broke `structure.ingest()` on a
  re-run. Fixed in `ingest-integrity`: triggers now delete the FTS row directly
  and are dropped/recreated by `init_db()`. Ref: `lifekit/db/schema.py`.
- **D11 — Items stage stores each candidate many times — HIGH — FIXED 2026-12-04.**
  3,852 rows for 614 distinct `item_key`s; `kept` is 547 rows for 120 keys.
  Cause: `all_items.extend(section_items)` sat inside the window loop in
  `lifekit/items/stage.py`; `merged_into` was NULL on all 399 merged rows.
  Fixed in `fix-item-duplication` (archived): one row per candidate, exact
  copies and model merges both point at the kept row. The reviewed 2026-11-30
  run predates the fix and still shows 103 duplicate `item_key`s; the next items
  run applies the exact-key guard, and paraphrased repeats are covered by
  `item-quality-guards` (draft).
- **D12 — Extraction prompt contradicts content validation — HIGH — FIXED 2026-12-05.**
  2,271 of 3,852 candidates were `rejected_invalid`; 2,100 cited a missing
  `why_it_matters`, present in only 1,078 of 3,238 insight rows. The prompt
  called content fields optional while the card models require them. Fixed in
  `item-extraction-prompt-alignment` (archived): one measured section dropped
  from 59.0% to 5.5% invalid (model also changed, so not a pure prompt effect).
- **D13 — Section references are unenforced — MEDIUM — FIXED 2026-12-05.**
  `(book_id, section_idx)` had no foreign key; `structure.ingest()` reassigns
  `idx` and could leave old items pointing at a different section with the same
  number. Fixed in `ingest-integrity`: `BEFORE INSERT` triggers reject orphan
  passages/items, and structure re-ingest aborts unless `--replace` is passed.
  Audit on a 2026-12-05 copy of the real DB: 0 orphan items in 3,852 and 0
  orphan passages in 196.
- **D14 — Grounding is window-only; no citation span — LOW — OPEN.**
  A quote spanning more than one passage across a window boundary is rejected
  as `rejected_ungrounded`; only the first passage is stored and there are no
  offsets. Fix drafted: `quote-grounding-citations`.

### Spec-vs-reality notes (honesty, not defects)

- **H1 — Coach functions are not exposed via MCP — FIXED 2026-09-18.** Commit
  `4808e0d` registers the tools; `tests/test_mcp_server.py` covers them. The
  original report: `lifekit/coach.py`
  implements `list_exercises`, `get_exercise`, `log_completion`, `next_exercise`
  (and search/due/ideas/progress) and `tests/test_coach.py` covers them, but
  `lifekit/mcp/server.py` does not register the tools. Resolved by Step 8 task
  8.4. Ref: `lifekit/mcp/server.py`, `../arch/testing.md`.
- **H3 — `validate_exercise` ignores `extra_quotes`.** The Step 4 proposal says
  it checks them; only the `validate_book` path does. The code comment admits it
  (`lifekit/validate/validator.py` line 26). Status: OPEN. Suggested
  disposition: align the proposal text with reality, or thread `extra_quotes`
  through `validate_exercise`.
- **H4 — `validation_log` duplicates on re-run.** `validate_book` appends on
  every run (it's a log — acceptable, but consumers should query the latest).
  Ref: `lifekit/validate/validator.py`. Status: OPEN / accepted. Suggested
  disposition: document "query latest per (book_id, exercise_id, check_type)"
  if it ever confuses anyone.

*Reconciled 2026-10-15:* `H2` and `P1` appeared in an older ROADMAP summary but
were never defined anywhere; dropped. `H1` was referenced (STATUS, Step 8) but
never defined in BACKLOG — written up above. D9's claim that A5/A21 said
`qwen3.8:27b-q8_0` was wrong (they say `qwen3.6:latest`) and is corrected here.

### Portability / hygiene

- **P2 — `test_split_dyl_pdf` hardcodes an absolute VM path**
  (`tests/test_chapter_splitter.py` line 23). Passes here, errors on any other
  machine — real-PDF coverage evaporates outside this VM. Status: OPEN.
  Suggested disposition: `Path.resolve()`/skip when absent, or read the path
  from an env var.
- **P3 — Dead no-op loop** (`for c in chapters: c.title = c.title`) in
  `lifekit/store/chapter_splitter.py` line 241. Status: OPEN. Suggested
  disposition: delete (trivial cleanup).
- **P4 — Two `EmptyPDFError` classes** (`lifekit/store/pdf_ingester.py:37`,
  `lifekit/store/chapter_splitter.py:27`). Status: OPEN. Suggested disposition:
  consolidate to one shared exception.
- **P5 — `book_id_for` hashes the raw path** (`lifekit/books/registry.py` lines
  10–12): relative vs absolute paths to the same file produce different book
  ids. Status: OPEN. Suggested disposition: `Path.resolve()` before hashing.
- **P6 — LIKE wildcards unescaped** in `lifekit/books/search.py` lines 26, 35: a
  query containing `%`/`_` matches more than intended. Status: OPEN. Suggested
  disposition: escape wildcards in the query before binding.

## Future ideas

Feature ideas for the extraction pipeline and content model, to build only
after the core Today loop proves itself in dogfooding. Informed by a 2026-09-19
review of `virgiliojr94/book-to-skill`, filtered to the product vision: LifeKit
is an off-the-shelf app, not an agent skill/harness add-on — borrow backend, UX,
and how-to-content ideas only, never vision-changing ones.

- **F1 — Decision-rule extraction.** *Covered in v1: the `rule` item kind
  (`item-extraction-v2`).* New extraction type: conditional guidance
  ("when *situation*, do *action*"), e.g. DYL's "when stuck → mind-map, talk to
  people, or prototype". More situational than a key idea, lighter than an
  exercise; feeds the daily "one idea to remember" slot and situational chat
  answers.
- **F2 — Anti-patterns as first-class extraction.** *Covered in v1: the
  `pitfall` item kind.* Named mistakes with why to
  avoid them, e.g. DYL's dysfunctional beliefs. Guardrails complementing
  exercises; strong "one idea to remember" candidates.
- **F3 — Per-book glossary with chapter refs.** *Covered in v1: the `term`
  item kind.* Named vocabulary per book (DYL:
  Grok, AEIOU, Odyssey Planning...). Powers chat ("what does X mean?") and the
  revisit-lessons vertical.
- **F4 — "Preserve the author's precision" in Step 3 dedupe.** Explicit rule +
  test: never merge distinct named frameworks on normalized titles ("The 5 Whys"
  ≠ "ask why repeatedly").
- **F5 — Analyze-only mode + pre-flight cost estimate.** Before a long eval
  extraction, run analysis only and report what was found plus estimated
  token/time cost, then ask to proceed.
- **F6 — Per-book content-type profile.** An analyze pass detects which content
  types a book actually contains; extraction runs only the relevant extractors;
  everything is stored with a `kind` field so the feed and the Library surface all
  kinds uniformly. (Subsumes F5's analyze pass.)
- **F7 — Update/fold-in for companion sources.** Merge a related source (e.g.
  the DYL workbook) into an existing book record instead of a fresh ingest.
- **F8 — Fail-fast PDF probing.** Detect scanned / image-only PDFs up front and
  stop with a helpful message (what to install, or "run OCR first").
- **F9 — Hybrid search + rerank pipeline.** Chat retrieval today is SQLite FTS5
  keyword-only. The proven shape: dense + sparse retrieval → rerank → answer,
  with passage cleaning before rerank. The concrete "RAG quality upgrade".
- **F10 — Parent-child chunking.** Retrieve small chunks, expand to the parent
  section for answer context. Strictly better than today's contiguous sections;
  the natural fix for D4.
- **F11 — Adaptive chunking granularity.** Different chunking per content type
  instead of one setting per book. Pairs with F6.
- **F12 — FAQ-shaped storage for rules/anti-patterns.** *Covered in v1: every
  item kind is a typed card (`card-types-v1`).* F1/F2 items are
  FAQ-shaped; store them as such rather than forcing them into the
  exercise/key-idea schema.
- **F13 — Citation popovers in coach replies.** Free chat is retired (D10).
  A coach reply shows which passage grounds it; tap to inspect.
- **F14 — Auto-tag extracted items by theme.** Tag exercises/ideas/rules by
  theme to give the Library filters and feed F6 content profiles.
- **F15 — Interlinked concept pages for the Library.** Auto-generated,
  interlinked pages per concept/exercise/term (WeKnora's Wiki mode *minus* the
  knowledge graph, which stays rejected).

Retrieval-roadmap items F9–F15 borrow the retrieval core only from
Tencent/WeKnora; its knowledge graph, multi-workspace RBAC, agent sandboxes, IM
channels, and Langfuse observability were deliberately excluded.

## Done

| Slice | Shipped | Notes |
|-------|---------|-------|
| Slice 6 — `card-comments` | 2026-12-13 | Thread per card; comment stored before the model call; Retry keeps the comment; reply reactions; coach grounding in `lifekit/serve/coach.py`. Browser checks 2.2 and 2.4 still open. Archive after merge. |
| Slice 5 — `feed-v1` | 2026-12-07 | `/api/feed`, card like/dislike with undo, "start where you left off", header count and "show earlier cards"; daily briefing, completions, and idea-signal routes removed; 14 feed API tests. Browser check 2.3 still open. Archive after merge. |
| LLM provider — `lemonade-provider` | 2026-12-13 | Lemonade at `127.0.0.1:13305`, model `Ornith-1.5-9B-Loom`, reuses the OpenRouter transport; runtime config switched; one coach reply proven end to end. Archive after merge. |
| Card type icons — `card-type-icons` | 2026-12-12 | Inline SVG glyph per card type in the card badge. Archive after merge. |
| Slice 4 — `card-generation` | 2026-12-06 | `cards` table (guarded migration), code-built OpenUI layouts per type, stable UUIDv5 ids, question cards (reuse + `--force`), retirement, card library and parse check; `lifekit ingest --from cards`; 159 tests pass. Live `dyl` run: 133 cards (60 insight, 54 practice, 13 question, 5 habit, 1 reflect), 427 collisions from the pre-fix items run. Archived at `../../openspec/changes/archive/2026-12-12-card-generation/`. |
| Slice 3 — `item-extraction-v2` | 2026-12-04 | `items` table + stage; typed extraction (windows with overlap, 3-attempt retry), content validation, quote anchoring, chapter/book consolidation, usefulness judge; `lifekit eval usefulness label|report`; 33 tests in `test_items.py`. Usefulness review closed 2026-12-06: 27 of 28 sampled items judged useful, precision 0.92 on the 13 judge-kept items; the formal report says FAIL only because 28 < 30 labels. Follow-ups: `item-quality-guards`. |
| Slice 2 — `book-model-v1` | 2026-11-27 | `sections`, `passages`, `runs` schema; structure stage; `lifekit ingest`; `lifekit book sections` / `set-kind`. |
| Slice 1 — `card-types-v1` | 2026-11-27 | Five card types in `card_types.toml` + loader; Pydantic content models, `spec()`, `validate_card()`. |
| Slice 0 — `feed-only-ui` | 2026-11-27 | Feed is the only page; sidebar, chat, journal, and free-chat API removed. Archived at `../../openspec/changes/archive/2026-11-27-feed-only-ui/`. |
| Chat token streaming (SSE) | 2026-11-22 | Commit `072297a`. card-comments reuses the SSE events. |
| Chat layout — DeepTutor-style single-column + sidebar Recent | 2026-10-15 | `/chat` single-column, sidebar collapsible "Recent" with recency grouping, rename/delete, "New chat"; `/chat/<id>` deep links, `/c/<id>` redirects. Fixed `TabContext` route sync. Spec archived at `../../openspec/archives/chat-layout-deeptutor-recent/`. |
| Chat placeholder title | 2026-10-15 | Sentinel "New conversation"; replaced by the first 60 chars of the first user message (once). Spec archived at `../../openspec/archives/chat-placeholder-title/`. |
| Chat Surface **b** — open conversation + composer | 2026-10-07 | `ChatView` composes `MessageList` + `ChatInput` + title header; `MasterComposer` → `POST /api/conversations`. |
| Journal Surface — `/journal` route | 2026-10-07 | Placeholder page; sidebar row navigates via `router.push`. |
| Chat Surface **a** — `/chat` route + conversation list | 2026-10-07 | `useConversations` fetches `GET /api/conversations`; `ConversationsList` repurposed. |
| Chat markdown rendering | 2026-10-01 | `react-markdown` + `remark-gfm`; hand-rolled `.lk-prose`; prompt asks for Markdown. Spec archived at `../../openspec/archives/chat-markdown-rendering/`. |
| Chat pending feedback | 2026-10-01 | Optimistic user message + dashed "Thinking…" row; server replies before persisting. Spec archived at `../../openspec/archives/chat-pending-feedback/`. |
| Sidebar nav model | 2026-10-01 | Two columns → one; `IconTab` → `NavRow`. Spec archived at `../../openspec/archives/sidebar-nav-model/`. |
| Settings icon + lucide panel icons | 2026-10-01 | Gear tab at strip bottom; collapse/expand via `panel-left-open`/`panel-left-close`. |
| Sidebar refinements | 2026-10-01 | Collapse toggle moved to the panel's top-right. Spec archived at `../../openspec/archives/sidebar-refinements/`. |
| UI design language overhaul | 2026-09-30 | Every component on the `--lk-*` tokens; zero colour literals. Spec archived at `../../openspec/archives/ui-design-language-overhaul/`. |
| Sidebar layout shell | 2026-09-30 | Icon strip (Feed/Journal/Chat) + collapsible panel. Spec archived at `../../openspec/archives/sidebar-layout-shell/`. |
| Dark theme | 2026-09-29 | `light-dark()` tokens; `ThemeToggle` pins the scheme per-app. Spec archived at `../../openspec/archives/dark-theme/`. |
| Step 13 — UI: feed + conversations (4 slices) | 2026-09-24 | 13a feed API, 13b feed screen, 13c conversation view, 13d serve command. `lifekit ui` boots both. Archived at `../../openspec/archives/step-13-ui-feed-conversations/`. |
| Steps 1–7 — pipeline, coach tools, multi-book, scheduling | 2026-09-15 | Chapter splitter → extraction → reduce → validation harness; coach MCP tools; multi-book registry; FSRS-style scheduling. Archived under `../../openspec/archives/step-1…step-7*/`. |

## Open questions

1. Learning runtime: evolve `lifekit/mcp/server.py` in place, or a second server
   beside it? (Parked with the program layer.)
2. Dogfood exit check (`ROADMAP.md` → Dogfood exit check). v1 is code-complete,
   so decide it before dogfood starts; `reaction-set` restates the dislike
   measures. Draft: use the feed on at least 10 of 14 days; at
   most 20% of reacted cards disliked; at most 20% of coach replies disliked.
3. ~~Usefulness precision target for item extraction v2~~ — decided
   2026-11-29: at least 0.8.
4. ~~Re-ingest policy~~ — decided 2026-12-04: abort by default when the book
   has items; `--replace` deletes items before passages and sections in one
   transaction. `--from items` is unaffected.
5. Card citation. Slice 4 shows the book title and chapter from the card's
   `book_id` / `section_idx` and includes them in the card's source block for
   chat context. Decide whether it also shows *where inside the chapter*;
   `quote-grounding-citations` is only needed for that.

## Locked assumptions

Step 0 (locked 2026-09-14) — canonical text. One-liners with IDs live in
[`ASSUMPTIONS.md`](ASSUMPTIONS.md).

- PDF and EPUB (EPUB added 2026-11-27 by `book-model-v1` — same PyMuPDF splitter).
  No audio, YouTube.
- Text-layer PDFs only: scanned/image PDFs refused with a clear error, never
  silently ingested.
- PDFs are well-formed with an embedded TOC; the splitter reads the TOC first,
  heuristics only as fallback. Pathological PDFs (corrupt files, no TOC +
  undetectable headings, exotic layouts) are out of scope for MVP.
- English-language self-help books.
- Single user, local machine, Ollama running (configured model; see D9).
- Books are chapter-detectable; fixed-size sections as fallback.
- Extraction need not be perfect — misses are fine; systemic failures get
  flagged, not silently shipped.
- No auth, no cloud, no sync.
