# Data model

<!-- The diagram below is generated. Do not edit it by hand.
     To update it, run from backend/: paracelsus inject ../docs/dataModel.md -->
<!-- BEGIN_SQLALCHEMY_DOCS -->
```mermaid
erDiagram
  availability {
    INTEGER pair_id PK,FK
    ENUM day PK
    ENUM period PK
  }

  pair {
    VARCHAR human_name
    VARCHAR dog_name
    ENUM dog_sex "nullable"
    VARCHAR dog_breed "nullable"
    BOOLEAN is_sterilized "nullable"
    INTEGER dog_age "nullable"
    ENUM dog_size "nullable"
    VARCHAR phone_number "nullable"
    VARCHAR city "nullable"
    BOOLEAN has_vehicle "nullable"
    BOOLEAN informal_address "nullable"
    DATE met_on "nullable"
    VARCHAR meeting_context "nullable"
    TEXT notes "nullable"
    INTEGER id PK
  }

  pair_trait {
    INTEGER pair_id PK,FK
    INTEGER trait_id PK,FK
    TEXT note "nullable"
  }

  trait {
    VARCHAR name UK
    VARCHAR color
    ENUM kind
    INTEGER id PK
  }

  pair ||--o| availability : pair_id
  pair ||--o| pair_trait : pair_id
  trait ||--o| pair_trait : trait_id

```
<!-- END_SQLALCHEMY_DOCS -->

## Tables

- **pair**: one human and their dog. Only `human_name` and `dog_name` are required.
- **trait**: a shared reference list of characters and problems, seeded by a migration. Each name is unique.
- **pair_trait**: links a pair to its traits. The composite primary key prevents the same trait twice on a pair. `note` describes how the trait shows in this particular dog.
- **availability**: the weekly time slots when a pair is usually available, as a day and a period of the day (morning, afternoon or evening). The composite primary key prevents the same slot twice for a pair.

## Conventions

- Enums are stored as their values (e.g. `small`), not their member names, through `values_enum`.
- Long free text uses `TEXT`; short strings use `VARCHAR`.