# Architecture

How LifeKit's pillars connect, and how data flows through them at runtime.
The pillar definitions live in [`.agents/intent.md`](../../.agents/intent.md);
this page draws them. The contract behind every arrow: local-first, single
user, localhost, no auth / no cloud / no sync (A24).

## Pillar blocks and connections

```mermaid
flowchart TB
    subgraph P1["1 · Book pipeline (intake)"]
        direction LR
        SPLIT[Chapter splitter]
        EXTRACT[Extractor]
        REDUCE[Reduce / dedupe]
        VALIDATE[Validation harness]
        SPLIT --> EXTRACT --> REDUCE --> VALIDATE
    end

    subgraph P2["2 · Book store & model"]
        DB[(SQLite store)]
        REG[Book registry]
    end

    subgraph P3["3 · Resurfacing engine (parked)"]
        FSRS[FSRS scheduler<br/>no reader since slice 5]
    end

    subgraph P4["4 · Coach actions"]
        TOOLS[MCP tools<br/>list / get / log / next]
    end

    subgraph P5["5 · Retrieval (RAG)"]
        RAG[Chunk + retrieve]
    end

    subgraph P6["6 · Grounded coach comments"]
        direction LR
        CHAT[Card comment + coach reply]
        LLM[LLM provider<br/>Ollama default]
        CHAT <--> LLM
    end

    subgraph P7["7 · Feed UI (Node.js)"]
        direction LR
        FEED[Feed cards + reactions]
    end

    P8["8 · Program layer (future)<br/>sessions · momentum · interviewer"]

    P1 -->|"validated book (book_id):<br/>sections · items · cards"| P2
    P2 -.->|"parked: FSRS tables, no reader"| P3
    P2 <-->|"read exercises<br/>log completions"| P4
    P2 -->|"book content"| P5
    P5 -->|"grounded context"| P6
    P2 <-->|"conversations table"| P6
    P2 <-->|"cards + card_state out<br/>reactions in"| P7
    P6 <-->|"comment in, reply out"| P7
    P8 -.->|"future reads/writes"| P2
```

Reading notes:

- The **store (2)** is the hub: every pillar reads from or writes to it, and
  nothing talks behind its back. That is what makes the pillars independently
  workable — each one's contract is "this shape in, that shape out" of the store.
- The **UI (7)** never touches scheduling or the LLM directly. It calls the
  feed API for cards, reactions, and comments; the server owns the order, the
  paging, the threads, and the state.
- **Coach comments (6)** are a thin surface over retrieval (5) + the LLM: they
  add one thread per card, not new knowledge. There is still no chat page.
- The **pipeline (1)** runs offline, before any of this. It never sees the
  user.

## Data flow: the feed

```mermaid
sequenceDiagram
    participant U as Reader
    participant UI as Feed UI (Node.js)
    participant API as Feed API (Flask)
    participant DB as SQLite store (2)

    U->>UI: opens the feed
    UI->>API: GET /api/feed
    API->>DB: active cards LEFT JOIN card_state
    DB-->>API: page of 20, total, cursors
    API-->>UI: cards + book + cursors
    UI-->>U: cards in reading order

    U->>UI: like / not useful
    UI->>API: PUT /api/cards/:id/reaction
    API->>DB: card_state upsert + card_events row
    DB-->>API: ok
    API-->>UI: {reaction}
```

Design rules the wiring enforces:

- **No arrow from UI to LLM.** The UI never prompts the model; card programs
  were written at ingest time.
- **No arrow from UI to scheduling.** The feed lists cards in book order and
  starts at the furthest card the reader responded to. Nothing resurfaces.
- **Reactions are facts, not grades.** They live in `card_state` and
  `card_events`, never in `cards`, so a pipeline run cannot touch them.

## Data flow: a card comment

```mermaid
sequenceDiagram
    participant U as Reader
    participant UI as CommentBox
    participant API as POST /comments
    participant DB as SQLite store (2)
    participant M as Ollama

    U->>UI: writes a comment
    UI->>API: {text}
    API->>DB: get-or-create thread, insert comment, set responded_at
    API-->>UI: first SSE event: the stored comment
    API->>M: coach prompt (grounded)
    loop stream
        M-->>API: chunk
        API-->>UI: {"delta"}
    end
    API->>DB: insert coach message
    API-->>UI: {"done": true, "reply": {...}}
```

A model failure ends the stream with `{"error"}`. The comment stays, and
`POST /api/cards/<id>/comments/retry` replies to the last unanswered comment.

## D1: Item-extraction pipeline (slice 3)

```mermaid
flowchart TD
  S[body sections] --> W[windows<br/>passage-aligned, 1-passage overlap]
  W --> X[extract call per window]
  X --> V{content valid?<br/>activity has author_instructs?}
  V -- no --> RI[rejected_invalid]
  V -- yes --> G{quote in window?}
  G -- no --> RU[rejected_ungrounded]
  G -- yes --> A[anchor to passage]
  A --> C1[consolidate per chapter]
  C1 --> C2[consolidate per card type, whole book]
  C2 --> J[judge in batches of 10]
  J -- rating < 4 --> RN[rejected_not_useful]
  J -- rating ≥ 4 --> K[kept → card generation]
```

### Item statuses

| Status | Meaning |
|--------|---------|
| `kept` | Passed all gates; eligible for card generation. |
| `merged` | Duplicate of a `kept` item; points to it via `merged_into`. |
| `rejected_invalid` | Content validation failed (missing fields, wrong cadence, anecdote as activity). |
| `rejected_ungrounded` | Quote not found in the window text after normalization. |
| `rejected_not_useful` | Judge rating below threshold (default 4); fail codes: `generic`, `meta`, `story`, `fragment`. |

These statuses are stored in the `items` table. The judge ratings (`useful_rating`, `fail_codes`, `reason`) are internal pipeline data and never reach the UI.

## D2: Card generation (slice 4)

`lifekit ingest --book <id> --from cards` turns kept items into stored cards.
It writes `cards.card_ui` (OpenUI Lang) in Python from a fixed layout per type;
no model writes card UI. The only model calls write the question and the
author's answer for one question card per chapter.

```mermaid
flowchart TD
  K[kept items] --> C[one card per item]
  K --> Q[pick one insight per chapter]
  Q --> R{same content + prompt hash?}
  R -- yes --> U[reuse stored question]
  R -- no --> M[model call: question + answer]
  M --> V{valid?}
  V -- no, tries < 3 --> M
  V -- no, tries = 3 --> F[record in run counts, no card]
  V -- yes --> L
  U --> L[order, number 1..N, build card_ui]
  C --> L
  L --> S[upsert cards]
  S --> T[retire ids not produced]
```

- A card id is `uuid5(ns, "<book>|<type>|<normalized quote>")`, so a re-run
  keeps the user's comments and reactions attached.
- A re-run retires missing ids instead of deleting them; producing an id again
  un-retires it.
- Question cards reuse a stored answer when the source content hash and prompt
  hash are unchanged, unless `--force` is passed. After three invalid attempts
  the chapter gets no question card and the run counts record the item key and
  errors.
- Positions number 1..N in reading order; each chapter's question card is the
  last card of that chapter.

### Card library

`frontend/src/lib/cardLibrary.tsx` holds `FeedCard` (root), `SourceLabel`,
`TextContent`, `Quote`, `Steps`, and `AuthorAnswer`. `TextContent` and `Quote`
live in `openuiShared.tsx` and are also in the chat library, so a coach reply
quotes the book in the same style as a card. `AuthorAnswer` hides the answer
until the host's `CardContext` says the reader has commented.

### Parse check

`frontend/scripts/validate_openui.mjs` loads
`lifekit/cards/openui_card_schema.json` and parses programs with the real
OpenUI parser. `tests/test_card_render.py` sends one sample of every card type,
plus escaping samples, through it. Node is needed only for tests, not at
ingest. `npm run gen:openui` regenerates the prompt and the card schema; a test
fails when either artifact's source hash is stale.

### Sections and references

`sections.id` is an unused surrogate key. `(book_id, idx)` is the logical key:
`passages` and `items` point at it through `(book_id, section_idx)`, and
`BEFORE INSERT` triggers reject a pair with no matching section. `idx` is
reassigned on every structure run, so a structure re-ingest aborts when the
book has items unless `--replace` is passed.

## D3: Feed (slice 5)

`lifekit/serve/feed.py` answers the feed and card-reaction routes;
`lifekit/serve/comments.py` answers the comment routes; `server.py` only wires
them.

```mermaid
flowchart LR
  P[feed/page.tsx] --> H[useFeed]
  H -->|GET /api/feed| API
  P --> F[FeedCardView]
  F --> X[CardContext provider]
  X --> R[Renderer cardLibrary]
  F --> B[ReactionBar]
  B -->|PUT reaction| API
  F --> S[CommentThread + CommentBox]
```

| Method | Path | Body | Result |
|--------|------|------|--------|
| GET | `/api/feed?book_id=&after=&before=` | – | `{book: {id, title} \| null, total, cards, prev_cursor, next_cursor}` |
| PUT | `/api/cards/<id>/reaction` | `{value: "like" \| "dislike" \| null}` | `{reaction}`; 404 unknown card; 400 bad value |
| GET | `/api/cards/<id>/comments` | – | `{messages}` oldest first; 404 unknown card |
| POST | `/api/cards/<id>/comments` | `{text}` | SSE: stored comment, deltas, then `{done, reply}` or `{error}`; 400 empty, 413 over 8,000 chars, 404 unknown card |
| POST | `/api/cards/<id>/comments/retry` | – | SSE reply for the last unanswered comment; 409 when there is none |
| PUT | `/api/messages/<id>/reaction` | `{value: "like" \| "dislike" \| null}` | `{reaction}`; 400 on a user message, 404 unknown message |

- Active cards: not retired, not disliked. A missing `card_state` row means no
  reaction and never responded.
- No cursor starts at the highest position among active cards the reader
  responded to, else the lowest active position. Pages are 20 cards.
- No `book_id` resolves to the book whose cards changed most recently, so there
  is no hardcoded default book.
- `card_state` (reaction + `responded_at`) and `card_events` (append-only log)
  live outside `cards` so the cards stage can rewrite rows without touching the
  reader's state. `card_events` feeds the dogfood active-days count.
- The feed entry carries `comment_count`, the last 2 messages (`recent`), and
  `answered`, so the page needs no extra request per card.
- The briefing routes and their helpers are gone. Their tables stay in the
  schema with no readers until a later cleanup.

## D4: Card comments (slice 6)

`lifekit/serve/comments.py` owns threads, comments, retry, and reactions;
`lifekit/serve/coach.py` builds the prompt; `server.py` streams the reply.

- One thread per card: `conversations.card_id` with a unique partial index.
  Created on the first comment with the card's book and title.
- The comment is stored and `card_state.responded_at` set before the model
  call. A failure never deletes it.
- Grounding uses the card's own book (not the pinned feed book), the card's
  content and quote, its passage and `n ± 1` neighbors in the same section, the
  top 3 `passages_fts` hits for the latest comment, and the thread oldest first.
  The context block is capped at 6,000 characters; FTS hits are cut first.
- Coach replies render through the OpenUI chat library; user comments render
  as markdown. `AuthorAnswer` opens when `CardContext.answered` turns true.
- The `python -m lifekit.store` ingest path is removed. `book_chunks` and
  `chapters` stay in the schema, frozen; `lifekit ingest` is the only ingest.
