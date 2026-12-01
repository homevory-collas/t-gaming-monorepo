# Handoff Specification

> **Purpose** – Summarise the architecture deliverables and hand‑off points for other teammates who will implement specific services, integrate with the platform, or extend the system.

## 1. Architecture Documents (this repo)
| File | Description | Owner |
|------|-------------|-------|
| `mysql_schema.md` | Multi‑tenant schema for projects, agents, tokens, wallets, audit_trail. | **You** (KIEN TRÚC SƯ) |
| `api_contracts.md` | OpenAPI 3.1 contracts for Token Factory, Board, Wallet, Agent Registry. | **You** |
| `network_topology.md` | Azure VNet, subnets, NSG, Private DNS, App Gateway/WAF diagram. | **You** |
| `ci_cd_pipeline.md` | GitHub Actions → ACR → ACA/AKS blue‑green pipeline spec. | **You** |
| `handoff_spec.md` | This file – handoff summary. | **You** |

## 2. Immediate Hand‑off Items

| Component | What is provided | What is expected next |
|-----------|------------------|-----------------------|
| **MySQL Schema** | ER diagram, table definitions, indexes, migration checklist. | Teammate A creates the actual migration scripts (Flyway/Liquibase) and sets up per‑tenant RLS policies. |
| **API Contracts** | OpenAPI 3.1 YAML for four services, common security scheme, example requests/responses. | Teammate B generates server stubs (Node/TypeScript, Python) using `openapi-generator` and adds business logic. |
| **Network Topology** | Azure diagram, subnet list, NSG rules, Private DNS entries, WAF config. | Teammate C provisions the Azure resources via Terraform/ARM templates, ensuring Private Endpoints and WAF rule sets. |
| **CI/CD Pipeline** | GitHub Actions workflow YAML, list of required secrets (`AZURE_CREDENTIALS`, `ACR_NAME`, etc.). | Teammate D integrates the workflow into the monorepo, adds branch‑specific triggers, and configures Azure Service Principals. |
| **Observability** (not listed but referenced) | OpenTelemetry collector config, Prometheus/Grafana dashboards, Loki for logs. | Teammate E sets up metric exporters and alerts for the new services. |

## 3. Shared Secrets & Credentials (to be stored in Azure Key Vault)
| Secret | Usage |
|--------|-------|
| `AZURE_CREDENTIALS` | Service‑principal for ARM/ Terraform actions. |
| `ACR_NAME` | Azure Container Registry hostname. |
| `KEY_VAULT_NAME` | Name of Key Vault containing encryption keys for token contracts. |
| `DATABASE_PASSWORD` | Master password for MySQL/PostgreSQL (rotated via Azure Key Vault). |

## 4. Communication Channels
- **Slack channel**: `#agent-platform-arch`
- **GitHub Projects board**: `agent-platform/architecture`
- **Weekly sync**: Every Monday 10 AM UTC (review progress, blocker removal).

## 5. Acceptance Criteria for Handoff
1. All five markdown files exist under `/agent-platform/core/architecture/`.
2. Schema scripts run successfully on a fresh Azure MySQL Instance and enforce tenant isolation.
3. At least one OpenAPI spec generates a working server stub that passes `npm test` / `pytest`.
4. Azure resources (VNet, subnet, NSG, App Gateway, Private DNS) are provisioned without errors.
5. GitHub Actions pipeline runs end‑to‑end on a push to `main` and deploys to either ACA or AKS (blue‑green switchable).
6. Documentation is cross‑referenced (links between files are valid).

## 6. Next Steps for Teammates
- **Teammate A**: Clone the repo, run `flyway migrate` using `mysql_schema.md`; add RLS policies.
- **Teammate B**: `openapi-generator-cli generate -i api_contracts.md -g typescript-node -o ./generated/server`.
- **Teammate C**: `terraform apply` using variables derived from `network_topology.md`.
- **Teammate D**: Add the workflow file to `.github/workflows/ci-cd.yml` and populate secrets in the repo settings.
- **Teammate E**: Deploy the OpenTelemetry collector chart and verify that traces appear in Jaeger.

**End of handoff specification.**