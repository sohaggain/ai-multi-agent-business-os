# Demo Video Script (target: 2:30–3:00)

**0:00–0:20 — Problem**
"Sales teams repeat the same research-qualify-log-outreach sequence for
every inbound lead. It's slow and inconsistent."

**0:20–0:40 — Architecture**
Show `docs/architecture.md` diagram. "Five agents, one LangGraph state
machine, human approval before anything touches the CRM or sends outreach."

**0:40–2:00 — Live demo**
1. Start the stack (`docker compose up`).
2. `POST /api/v1/runs` with a sample lead via `examples/requests.http`.
3. `GET` the run — show it paused at `awaiting_crm_approval`.
4. Approve CRM write — show the CRM agent's fake/HubSpot sync result.
5. Show the drafted outreach message, paused at `awaiting_outreach_approval`.
6. Approve outreach — show the final report with score, tier, and summary.

**2:00–2:30 — Technology**
"Vendor-agnostic LLM layer, swappable CRM adapters, MCP server alongside the
REST API, Redis idempotency, full offline-safe test suite."

**2:30–3:00 — Business value**
"Designed to cut manual lead-qualification work while keeping a human
firmly in control of every external action."
