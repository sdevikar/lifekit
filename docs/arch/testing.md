# Test map

How the test suite maps onto the code. The suite proves the pipeline is
*plumbed*, not that it *extracts* — the real-model eval (`qwen4:35b-a3b` on
home Ollama, ≥90% recall) is the quality gate (results in `evals/`).

193 tests (2026-12-13), 1 pre-existing failure (`test_split_dyl_pdf`, hardcoded VM path —
`KANBAN.md` P2). There is **no `conftest.py`**; tests skip gracefully when
fixtures are absent. Zero tests hit a real LLM — all model calls are
stubbed/mocked.

The frontend hook test is outside pytest: `cd frontend && node
--experimental-strip-types test_useComments.mjs`. It fakes the SSE body, so it
needs no server or model, and pins one user bubble + one coach bubble through
success, model failure, and a rejected post.

Read-only check for duplicate items (should return zero rows on a clean run):

```sql
SELECT book_id, item_key, COUNT(*) AS kept_rows
FROM items
WHERE status = 'kept'
GROUP BY book_id, item_key
HAVING COUNT(*) > 1;
```

| Suite | Tests | Covers |
|-------|-------|--------|
| `test_chapter_splitter` | 6 | TOC-first → heading-heuristic → fixed-size fallback order; image-only PDFs refused; chapters persistence idempotent. Builds synthetic PDFs with PyMuPDF; one test runs against the real *Designing Your Life* PDF (hardcodes a VM-absolute path — portability caveat, `KANBAN.md` P2). Does NOT cover corrupt PDFs (raw `fitz.FileDataError` escapes). |
| `test_split_cli` | 1 | Split CLI end-to-end on a synthetic PDF. Does NOT surface the `book_id` it persists under. |
| `test_extractor` | 9 | Ollama `chat` with `format=<json_schema>`, temperature 0.1, 3-attempt Pydantic retry loop, `chapter_title` backfill, oversized-chapter section path via Chonkie `RecursiveChunker`. All via stub Ollama clients. Sections are **contiguous, not overlapping** (`KANBAN.md` D4). |
| `test_reducer` | 7 | Deterministic dedupe (normalized-title keying, fuller record wins, ties keep first-seen); `dedupe_log` records every merge with a reason; re-runs don't duplicate rows. D1 regression: reduce → log completion + FSRS card → reduce again keeps identical IDs with downstream rows intact (FK enforced). |
| `test_validator` | 18 | Quote grounding is exact-substring (no fuzzy gaming); zero-extraction flag fires; judge sampling is seeded/deterministic. D2 regressions: validating without chapter text logs *skipped* (`passed` NULL), never failed; schema migration preserves old-format `validation_log` rows; CLI warns loudly when `--chapters` is omitted. |
| `test_coach` | 6 | Pure coach functions match spec: `list_exercises` pagination, `get_exercise` details, `log_completion`, `next_exercise` = first incomplete. |
| `test_coach_prompt` | 7 | The card-comment prompt: the card type's `coach_instruction`, grounding in the card's own book (never the pinned feed book), `n ± 1` neighbor passages, a missing `passage_id` falling back to the quote, the thread appearing once, the 6,000-character context cap, and an unknown card. No model call. |
| `test_comments_api` | 13 | Comment routes with a stub provider: the stored comment is the first SSE event and `responded_at` is set; a failed reply keeps the comment and removes the coach bubble; retry stores one reply, 409 when there is none; empty 400, too long 413, unknown card 404; two posts make one thread; reply reactions round-trip, 400 on a user comment, 404 unknown; the feed carries `comment_count`/`recent`/`answered`. |
| `test_mcp_server` | 5 | The coach functions as registered MCP tools: list, natural-language search, get, complete + progress, due + key ideas. |
| `test_multibook` | 4 | Registry idempotent with stable IDs; search isolates by book; cross-book grouping only when asked. Empty `book_ids` list still crashes (`KANBAN.md` D5). |
| `test_scheduler` | 6 | Real `fsrs` library used properly (`Scheduler`, `review_card`, `Card` to/from dict, `Rating` map) — no hand-rolled math; card state persists as JSON; due list ordered; default rating Good per spec. `review_exercise` on a bad ID still writes orphans (`KANBAN.md` D6). |
| `test_llm_config` | 9 | Provider/model resolution order (CLI flags > env vars > `~/.lifekit/config.json` > defaults); config never stores keys; invalid values rejected. |
| `test_llm_providers` | 6 | **Mocked transport, no network.** Ollama provider passes JSON schema + temperature 0.1; OpenRouter request shape (model, messages, Authorization header from env); missing key raises; factory defaults to Ollama; both satisfy the provider protocol. Does NOT prove a real API call succeeds. |
| `test_config_cli` | 5 | `lifekit config` get/set/show round-trips; secrets rejected from config file. |
| `test_feed_api` | 14 | Feed API: `/api/feed` (page shape, paging params, empty book, unknown book), reaction round trip, dislike leaves the feed, 400/404, the removed briefing routes return 404, idempotent schema, localhost-only binding, no default book. |
| `test_card_feed` | 15 | Feed queries against hand-inserted cards: disliked/retired left out, start at the furthest response, no responses starts at the first card, both paging directions and cursors, entry shape and comment hint, dislike/undo writes two events and keeps `responded_at`, reactions survive a card rebuild, default book by most recent change, no cards, unknown book, bad value, unknown card. |
| `test_ingest_integrity` | 6 | FTS5 delete/update triggers for passages and chunks (insert/update/delete round trips); `init_db()` keeps row ids and replaces broken triggers; structure re-ingest aborts with items present and names the count; `--replace` deletes items then rebuilds and the CLI exits 0; orphan item and passage inserts are rejected. |
| `test_items` | 33 | Item extraction: config loader, prompt-hash stability, window building (overlap + single long passage), quote anchoring (cross-passage + invented), per-type content validation (habit cadence, exercise without steps, anecdote stance), prompt drift guard (required fields derived from card content models must appear in `EXTRACT_SYSTEM`, plus `"80"`/`"daily"`/`"weekly"`), consolidation group rules (repeated, mixed type, unknown number), judge (meta rejected, specific kept, malformed batch retry), stage re-run replaces + stable key, exact-duplicate guard (three identical candidates → one `kept`, two `merged` pointing at it), model-merged items also point at their kept row, notes skipped, invented quote rejected, summary line, API routes never return judge verdict, labels survive re-extraction, usefulness eval (label/quit, hides verdict, resume, precision, too few labels, gate fail, exit code). All via stubbed provider. |
| `test_card_render` | 3 | Every card layout parses with the real OpenUI parser via `frontend/scripts/validate_openui.mjs` (all five types + escaping sample); step lists match their content; `lit()` round-trips quotes, backslashes, newlines, em dashes, and non-ASCII text. Skips when `node` is absent. |
| `test_card_generation` | 5 | Stable UUIDv5 ids normalize whitespace and case; content hash changes with content; chapter locator formatting; duplicate ids keep the lower position and count a collision; question source picks the highest rating then lowest position; positions number 1..N with each chapter's question last. |
| `test_cards_stage` | 6 | Kept items become cards and rejected items do not; question cards use the highest-rated insight and reuse stored answers on a second run (zero model calls); `--force` regenerates every question; three invalid attempts make no card and record the item key + errors; a missing card is retired while its comments survive; summary line counts cards, retired, per type, questions, reuse, failures, and model calls. |
| `test_cards_schema` | 1 | The old scaffold `cards` table is replaced in place, its rows preserved, and `init_db()` is idempotent. |
| `test_openui_artifacts` | 2 | `openui_prompt.py` and `openui_card_schema.json` carry a source hash that matches the three library files; the card schema lists exactly FeedCard, SourceLabel, TextContent, Quote, Steps, and AuthorAnswer. |
