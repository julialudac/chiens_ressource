# Data model

```mermaid
erDiagram
    pair ||--o{ pair_trait : has
    trait ||--o{ pair_trait : "is used in"

    pair {
        int id PK
        string human_name "required"
        string dog_name "required"
        enum dog_sex "M or F"
        string dog_breed
        bool is_sterilized
        int dog_age
        enum dog_size "small, medium or large"
        string phone_number
        string city
        bool has_vehicle
        bool informal_address "tutoiement"
        date met_on
        string meeting_context
        text notes
    }

    trait {
        int id PK
        string name UK
        string color "hex, e.g. #1B5E20"
        enum kind "character or problem"
    }

    pair_trait {
        int pair_id PK, FK
        int trait_id PK, FK
        text note
    }
```

## Tables

- **pair**: one human and their dog. Only `human_name` and `dog_name` are required.
- **trait**: a shared reference list of characters and problems, seeded by a migration. Each name is unique.
- **pair_trait**: links a pair to its traits. The composite primary key prevents the same trait twice on a pair. `note` describes how the trait shows in this particular dog.

## Conventions

- Enums are stored as their values (e.g. `small`), not their member names, through `values_enum`.
- Long free text uses `TEXT`; short strings use `VARCHAR`.