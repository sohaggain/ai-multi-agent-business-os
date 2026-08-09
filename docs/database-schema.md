# Database Schema

PostgreSQL via SQLAlchemy 2.0 (async). Three tables:

## `lead_runs`

One row per pipeline execution.

| Column | Type | Notes |
|---|---|---|
| `id` | `String(36)` PK | UUID |
| `idempotency_key` | `String(255)` unique | `{email}:{company}` or caller-supplied |
| `company_name` | `String(255)` | |
| `contact_name` | `String(255)` | |
| `contact_email` | `String(255)` | |
| `source` | `String(100)` | `manual` \| `n8n` \| `mcp` \| `api` |
| `status` | enum `RunStatus` | see below |
| `state` | `JSON` | full `PipelineState` snapshot after the most recent graph step |
| `error` | `Text`, nullable | populated on `FAILED` |
| `created_at` / `updated_at` | `DateTime` | |

`RunStatus` values: `pending`, `researching`, `qualifying`,
`awaiting_crm_approval`, `syncing_crm`, `awaiting_outreach_approval`,
`communicating`, `reporting`, `completed`, `failed`, `disqualified`.

## `agent_steps`

Audit trail, one row per agent execution within a run (currently written by
future instrumentation — the hooks exist in the model; wiring per-agent
timing/token capture is listed under Future Improvements).

| Column | Type | Notes |
|---|---|---|
| `id` | `String(36)` PK | |
| `run_id` | FK → `lead_runs.id` | |
| `agent_name` | `String(100)` | e.g. `research_agent` |
| `input_snapshot` / `output_snapshot` | `JSON` | |
| `tokens_used` / `latency_ms` | nullable int | for cost/perf observability |
| `succeeded` | `Boolean` | |
| `error` | `Text`, nullable | |
| `created_at` | `DateTime` | |

## `reports`

One row per completed (non-failed) run.

| Column | Type | Notes |
|---|---|---|
| `id` | `String(36)` PK | |
| `run_id` | FK → `lead_runs.id`, unique | one-to-one with `lead_runs` |
| `summary` | `Text` | |
| `lead_score` | `Integer` | |
| `recommended_next_action` | `String(255)` | |
| `full_payload` | `JSON` | full `PipelineReport` |
| `created_at` | `DateTime` | |

## Relationships

```mermaid
erDiagram
    LEAD_RUNS ||--o{ AGENT_STEPS : has
    LEAD_RUNS ||--o| REPORTS : produces
```

## Migrations

v1 uses `Base.metadata.create_all` on startup for local development
simplicity (see `app/main.py`). **Alembic is included in `requirements.txt`**
and should be initialized (`alembic init`) before any production deployment,
so schema changes are versioned rather than relying on `create_all`.
