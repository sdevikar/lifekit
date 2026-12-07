# Diagrams

## Database

```mermaid
erDiagram
    books ||--o{ sections : has
    books ||--o{ passages : has
    books ||--o{ runs : has
    books ||--o{ items : has
    runs  ||--o{ items : "produced by"
    sections ||--o{ passages : "idx (logical)"
    passages ||--o{ items : "passage_id, kept only"
    items ||--o{ items : "merged_into"
    section_kind_overrides }o--|| books : overrides

    books {
        text id PK
        text title
        text file_path
        text content_hash
    }
    sections {
        int id PK
        text book_id
        int idx "unique per book"
        int parent_idx
        int depth
        text title
        text kind "body/front/back..."
    }
    passages {
        text id PK "book:section:n"
        text book_id
        int section_idx "-> sections.idx"
        int n
        text text
    }
    runs {
        int id PK
        text book_id
        text stage "structure/items"
        text model
        text prompt_hash
        text counts "JSON"
        text status
    }
    items {
        int id PK
        text book_id
        int run_id
        int section_idx
        text passage_id
        int position
        text kind
        text card_type
        text stance
        text title
        text quote
        text content "JSON"
        text status
        int merged_into
        text reason
        int useful_rating
        text fail_codes
        text item_key
    }
```