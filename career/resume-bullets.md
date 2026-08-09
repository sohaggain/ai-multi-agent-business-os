# Resume Project Entry

### AI Multi-Agent Business Operating System
5-agent LangGraph pipeline automating lead research, qualification, CRM
sync, and outreach drafting, with human-in-the-loop approval gates.

- Designed and built a 5-agent LangGraph pipeline (Research, Sales, CRM,
  Communication, Reporting) with conditional routing and
  `interrupt_before`-based human approval gates before any CRM write or
  outreach send.
- Built a vendor-agnostic LLM abstraction supporting Anthropic Claude
  (forced tool-calling) and OpenAI (`json_schema` strict mode), switchable
  via a single environment variable, with every LLM output validated against
  a Pydantic schema.
- Implemented swappable CRM adapters (HubSpot, GoHighLevel, in-memory Fake)
  behind a common interface, with retry/backoff on transient failures and
  idempotent upserts.
- Exposed the same pipeline over three entrypoints — REST API, HMAC-signed
  n8n webhook, and an MCP server — sharing one `PipelineService` for a
  single source of truth on run state.
- Implemented Redis-backed idempotency (`SET NX`) to make webhook retries
  and duplicate form submissions safe, and PostgreSQL persistence of full
  run state and audit trail for every agent step.
- Delivered with an offline-safe pytest suite (fake LLM/CRM/Redis, no real
  API keys required), Docker/Compose, GitHub Actions CI, and full
  architecture/security/deployment documentation.
