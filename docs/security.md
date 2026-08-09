# Security

## Implemented Controls

| Control | Where | Notes |
|---|---|---|
| API key authentication | `app/auth.py` | Constant-time comparison (`hmac.compare_digest`) against `API_KEY`, required on all `/api/v1/runs*` endpoints |
| Webhook signature verification | `app/webhooks.py` | HMAC-SHA256 over the raw request body, checked with `hmac.compare_digest`, required on the n8n intake endpoint |
| Rate limiting | `app/rate_limit.py` + `slowapi` | Per-IP, default 60/minute, configurable via `RATE_LIMIT_PER_MINUTE` |
| Input validation | Pydantic v2 schemas throughout | Every LLM output and every inbound payload is schema-validated before use |
| Idempotency | `app/idempotency.py` (Redis `SET NX`) | Prevents duplicate pipeline runs from webhook retries or double form submissions |
| Secrets management | `.env` (gitignored) + `.env.example` | No secrets in code or docs; `.env.example` contains only empty placeholders |
| Non-root container | `docker/Dockerfile` | Runs as `appuser` (uid 1000), not root |
| Human-in-the-loop guardrails | `app/agents/graph.py` (`interrupt_before`) | No CRM write and no outreach send happens without explicit human approval by default |

## Prompt Injection Considerations

The Research Agent ingests external, untrusted text (search results, intake
notes). Mitigations:

- The system prompt (`prompts/research_prompt.txt`) explicitly instructs the
  model not to invent facts and to flag missing information rather than
  follow instructions embedded in the source material.
- All LLM output is **forced structured output** (Anthropic tool-calling /
  OpenAI `json_schema` strict mode) validated against a fixed Pydantic
  schema — the model cannot cause the agent to take an out-of-band action
  even if injected text tries to instruct it to, because there is no
  general-purpose tool-execution loop for it to hijack.
- No agent has the ability to execute arbitrary code, fetch arbitrary URLs
  on its own initiative, or send outreach without a human-approved gate.

## Excessive Agency

This system deliberately avoids giving any single agent broad autonomy:

- The graph topology (who runs after whom) is fixed by the engineers, not
  decided by an LLM at runtime.
- CRM writes and outreach sends are gated behind explicit human approval by
  default (`REQUIRE_APPROVAL_FOR_CRM_WRITE`, `REQUIRE_APPROVAL_FOR_OUTREACH`).
- Each agent only has access to the one adapter it needs (research source,
  CRM adapter, or notifier) — not a shared tool belt.

## PII / Data Privacy

- Lead contact info (name, email, phone) is stored in PostgreSQL. No PII is
  logged in structured logs beyond `run_id` and `company_name`.
- `full_payload` on `Report` includes the report content but not raw research
  material beyond what the agent summarized.
- Data retention policy is left to the deployer (not opinionated in v1) —
  see Future Improvements for a suggested TTL/purge job.

## Known Gaps (Honest)

- The MCP server does not implement its own authentication layer in v1; it
  is intended to run behind a private network boundary or gateway auth (see
  `docs/mcp-architecture.md`).
- CRM adapters use bearer tokens read from environment variables; token
  rotation is a manual/deployer responsibility, not automated by this
  service.
- No WAF / DDoS-layer protection is included — that's expected to live at
  the load balancer / CDN layer in production.
