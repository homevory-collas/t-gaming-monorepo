# MySQL Multi‑tenant Schema

> **Purpose** – Store projects, agents, tokens, wallets and an audit trail while providing isolation per tenant (project/organization). All tables use `tenant_id` as the primary partition key.

---
## 1. ER Overview
```mermaid
erDiagram
    TENANT {
        string id PK
        string name
        datetime created_at
    }
    PROJECT {
        string id PK
        string tenant_id FK
        string name
        string description
        datetime created_at
    }
    AGENT {
        string id PK
        string tenant_id FK
        string project_id FK
        string name
        string status
        datetime created_at
    }
    TOKEN {
        string id PK
        string tenant_id FK
        string project_id FK
        string symbol
        string decimals
        string contract_address
        datetime created_at
    }
    WALLET {
        string id PK
        string tenant_id FK
        string agent_id FK
        string address
        string network
        datetime created_at
    }
    AUDIT_TRAIL {
        bigint id PK
        string tenant_id FK
        string entity_type
        string entity_id
        string action
        jsonb old_values
        jsonb new_values
        string performed_by
        datetime created_at
    }
```

---
## 2. Table Definitions

### 2.1 `tenants`
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | `CHAR(36)` | PK, DEFAULT (uuid()) | UUID string |
| `name` | `VARCHAR(255)` | NOT NULL | Human‑readable tenant name |
| `created_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP | Creation timestamp |

### 2.2 `projects`
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | `CHAR(36)` | PK, DEFAULT (uuid()) | |
| `tenant_id` | `CHAR(36)` | FK → `tenants.id`, INDEX | |
| `name` | `VARCHAR(255)` | NOT NULL | |
| `description` | `TEXT` | NULLABLE | |
| `created_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP | |

### 2.3 `agents`
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | `CHAR(36)` | PK, DEFAULT (uuid()) | |
| `tenant_id` | `CHAR(36)` | FK → `tenants.id`, INDEX | |
| `project_id` | `CHAR(36)` | FK → `projects.id`, INDEX | |
| `name` | `VARCHAR(255)` | NOT NULL | |
| `status` | `ENUM('ACTIVE','INACTIVE','DRAFT')` | NOT NULL, DEFAULT 'DRAFT' | |
| `created_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP | |

### 2.4 `tokens`
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | `CHAR(36)` | PK, DEFAULT (uuid()) | |
| `tenant_id` | `CHAR(36)` | FK → `tenants.id`, INDEX | |
| `project_id` | `CHAR(36)` | FK → `projects.id`, INDEX | |
| `symbol` | `VARCHAR(32)` | NOT NULL, UNIQUE per tenant | Token ticker (e.g., $GAME) |
| `decimals` | `TINYINT` | NOT NULL, DEFAULT 18 | |
| `contract_address` | `CHAR(42)` | NOT NULL, UNIQUE | Ethereum/ Solana/ etc. address |
| `network` | `ENUM('ETH','BSC','SOL','POL')` | NOT NULL | |
| `created_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP | |

### 2.5 `wallets`
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | `CHAR(36)` | PK, DEFAULT (uuid()) | |
| `tenant_id` | `CHAR(36)` | FK → `tenants.id`, INDEX | |
| `agent_id` | `CHAR(36)` | FK → `agents.id`, INDEX | |
| `address` | `VARCHAR(255)` | NOT NULL, UNIQUE per agent | On‑chain wallet address |
| `network` | `ENUM('ETH','BSC','SOL','POL')` | NOT NULL | |
| `created_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP | |

### 2.6 `audit_trail`
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | `BIGINT` | PK, AUTO_INCREMENT | |
| `tenant_id` | `CHAR(36)` | FK → `tenants.id`, INDEX | |
| `entity_type` | `ENUM('PROJECT','AGENT','TOKEN','WALLET')` | NOT NULL | |
| `entity_id` | `CHAR(36)` | NOT NULL | PK of changed row |
| `action` | `ENUM('CREATE','UPDATE','DELETE')` | NOT NULL | |
| `old_values` | `JSON` | NULLABLE | State before change |
| `new_values` | `JSON` | NULLABLE | State after change |
| `performed_by` | `VARCHAR(255)` | NULLABLE | User/service account |
| `created_at` | `DATETIME` | NOT NULL, DEFAULT CURRENT_TIMESTAMP | |

---
## 3. Indexing & Partitioning Strategy
- **Primary key** on each table ensures uniqueness.
- **Secondary indexes**: `tenant_id` + `project_id` on `agents`, `tokens`; `tenant_id` + `agent_id` on `wallets`.
- **Partitioning**: Consider `TABLES PARTITION BY LIST (tenant_id)` if tenant count grows > 100k.
- **Audit table**: Composite index (`tenant_id`, `created_at`) for time‑range queries.

---
## 4. Multi‑tenant Safety Rules
1. Every INSERT/UPDATE must include `tenant_id`; application layer enforces mapping from JWT `sub` → `tenant_id`.
2. Row‑level security (RLS) policies can be added in MySQL 8.0+ to block cross‑tenant reads.
3. Token contract addresses are unique **per tenant**, allowing same symbol across tenants.
4. Audit entries capture who performed the change and the before/after state for compliance.

---
## 5. Migration Checklist
- [ ] Create `tenants` table and seed default org.
- [ ] Add `projects`, `agents`, `tokens`, `wallets` with foreign keys.
- [ ] Populate `audit_trail` triggers for CRUD on other tables.
- [ ] Verify backup plan (per‑tenant dump scripts).
- [ ] Run integration tests confirming isolation.