# Database schema

Implemented by Alembic revisions [20261107_01](../backend/migrations/versions/20261107_01_initial_schema.py)
and [20261107_02](../backend/migrations/versions/20261107_02_auth_tokens.py).
The generated SQL Server creation script is [schema.sql](schema.sql).

```mermaid
erDiagram
    users {
        uniqueidentifier id PK
        nvarchar name
        nvarchar username UK
        nvarchar email UK
        varchar password_hash
        datetime2 created_at
    }
    revoked_tokens {
        uniqueidentifier id PK
        varchar jti UK
        uniqueidentifier user_id FK
        datetime2 revoked_at
        datetime2 expires_at
    }
    password_reset_tokens {
        uniqueidentifier id PK
        uniqueidentifier user_id FK
        varchar token UK
        datetime2 created_at
        datetime2 expires_at
        bit used
    }
    groups {
        uniqueidentifier id PK
        nvarchar name
        datetime2 created_at
    }
    group_members {
        uniqueidentifier group_id PK,FK
        uniqueidentifier user_id PK,FK
        datetime2 joined_at
    }
    categories {
        int id PK
        nvarchar name UK
    }
    expenses {
        uniqueidentifier id PK
        uniqueidentifier group_id FK
        uniqueidentifier payer_id FK
        int category_id FK
        nvarchar description
        decimal total_amount
        varchar split_method
        date occurred_on
        datetime2 created_at
    }
    expense_splits {
        uniqueidentifier id PK
        uniqueidentifier expense_id FK
        uniqueidentifier debtor_id FK
        decimal amount_owed
    }
    settlements {
        uniqueidentifier id PK
        uniqueidentifier group_id FK
        uniqueidentifier sender_id FK
        uniqueidentifier receiver_id FK
        decimal amount
        int status
        date occurred_on
        datetime2 created_at
        datetime2 updated_at
    }

    users ||--o{ revoked_tokens : revokes
    users ||--o{ password_reset_tokens : requests
    groups ||--o{ group_members : has
    users ||--o{ group_members : is_member_of
    groups ||--o{ expenses : contains
    users ||--o{ expenses : pays
    categories ||--o{ expenses : categorizes
    expenses ||--o{ expense_splits : is_split_into
    users ||--o{ expense_splits : owes
    groups ||--o{ settlements : contains
    users ||--o{ settlements : sends
    users ||--o{ settlements : receives
```

Columns are non-null except optional revocation metadata (`revoked_tokens.user_id`
and `revoked_tokens.expires_at`). UUIDs come from Python; timestamps default to UTC.
Applications must explicitly update `settlements.updated_at` when changing a row.

- Money uses `decimal(19,2)`: totals/repayments must be positive; shares may be zero.
- Membership is keyed by `(group_id, user_id)`; each expense/debtor split is unique.
  A settlement's sender and receiver must differ.
- Category IDs are fixed reference keys: `1 = Jedzenie`, `2 = Transport`, `3 = Inne`.
- Authentication tokens store revoked JWT IDs (`jti`) and single-use password reset
  tokens (`used` defaults to `0`).
- Foreign keys prevent deleting referenced rows. Membership eligibility and shares
  adding up to the total are not enforced by the database.
- `split_method` and settlement `status` have no database enum constraints yet.

See [db/schema.py](../backend/db/schema.py) for exact column definitions.
