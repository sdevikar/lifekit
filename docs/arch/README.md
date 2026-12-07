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

    subgraph P3["3 · Resurfacing engine"]
        FSRS[FSRS scheduler]
        BRIEF[Daily briefing]
        FSRS --> BRIEF
    end

    subgraph P4["4 · Coach actions"]
        TOOLS[MCP tools<br/>list / get / log / next]
    end

    subgraph P5["5 · Retrieval (RAG)"]
        RAG[Chunk + retrieve]
    end

    subgraph P6["6 · Grounded chat"]
        direction LR
        CHAT[Coach conversation]
        LLM[LLM provider<br/>Ollama default]
        CHAT <--> LLM
    end

    subgraph P7["7 · Feed UI (Node.js)"]
        direction LR
        FEED[Feed cards]
        CONVV[Conversation view]
        FEED <--> CONVV
    end

    P8["8 · Program layer (future)<br/>sessions · momentum · interviewer"]

    P1 -->|"validated book (book_id):<br/>chapters · sections · exercises · key ideas"| P2
    P2 <-->|"completions + signals in<br/>briefing out"| P3
    P2 <-->|"read exercises<br/>log completions"| P4
    P2 -->|"book content"| P5
    P5 -->|"grounded context"| P6
    P2 <-->|"conversations table"| P6
    P3 -->|"today's exercise · resurfaced idea · fading ideas"| P7
    P4 <-->|"GET briefing · POST Mark done / Still with me"| P7
    P6 <-->|"open seeded chat · messages"| P7
    P8 -.->|"future reads/writes"| P2
```

Reading notes:

- The **store (2)** is the hub: every pillar reads from or writes to it, and
  nothing talks behind its back. That is what makes the pillars independently
  workable — each one's contract is "this shape in, that shape out" of the store.
- The **UI (7)** never touches scheduling or the LLM directly. It calls the
  briefing (3), the actions (4), and the chat (6) — the deterministic runtime
  owns all decisions.
- **Chat (6)** is a thin surface over retrieval (5) + the LLM: it adds
  conversation state and card seeding, not new knowledge.
- The **pipeline (1)** runs offline, before any of this. It never sees the
  user.

## Data flow: the daily loop

The observable loop from the intent — open feed, do the exercise, Mark done,
talk about it, start a chat, back to feed — wired end to end:

```mermaid
sequenceDiagram
    participant U as Swapnil
    participant UI as Feed UI (Node.js)
    participant ENG as Resurfacing engine (3)
    participant ACT as Coach actions (4)
    participant DB as SQLite store (2)
    participant CH as Grounded chat (6)
    participant RAG as Retrieval (5)
    participant LLM as LLM provider

    U->>UI: opens feed
    UI->>ENG: GET /briefing/today
    ENG->>DB: read completions + idea signals
    DB-->>ENG: history
    ENG-->>UI: today's exercise · resurfaced idea · fading ideas
    UI-->>U: feed cards

    U->>UI: Mark done (exercise card)
    UI->>ACT: POST log_completion(exercise_id)
    ACT->>DB: write completion + provenance

    U->>UI: Still with me (idea card)
    UI->>ACT: POST idea signal(idea_id, remembered)
    ACT->>DB: write signal → feeds FSRS

    U->>UI: Talk about this (card)
    UI->>CH: open conversation seeded on card
    CH->>DB: load conversation + card context

    U->>CH: message
    CH->>RAG: retrieve(query, book_id)
    RAG->>DB: read chunks
    DB-->>RAG: passages
    RAG-->>CH: grounded context
    CH->>LLM: reply with context
    LLM-->>CH: prose
    CH->>DB: persist turn
    CH-->>UI: message
    U->>UI: ‹ Feed (back to home)
```

Design rules the wiring enforces:

- **No arrow from UI to LLM.** The UI never prompts the model directly; all
  prose goes through the chat pillar, which the runtime supervises.
- **No arrow from chat to scheduling.** A conversation can log what the user
  did (via coach actions), but it cannot change what resurfaces — only the
  FSRS engine decides that, from recorded signals.
- **Signals, not grades.** "Still with me" and completions flow into the
  store as plain facts; no probabilities or mastery states ever reach the UI.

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
