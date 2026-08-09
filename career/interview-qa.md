# Interview Preparation — AI Multi-Agent Business Operating System

## Project-Specific Questions

**1. Walk me through what happens when a lead comes in.**
It enters via REST, a signed n8n webhook, or MCP, and is handed to
`PipelineService.start_run`, which claims a Redis idempotency key, persists
a `LeadRun` row, and invokes the LangGraph pipeline: Research → Sales →
(conditional) → CRM → Communication → Reporting, pausing at two human
approval gates along the way.

**2. Why five agents instead of one agent with a big prompt?**
Each stage has a distinct, testable output contract (research brief vs.
sales assessment vs. outreach draft). Splitting them keeps each prompt
focused, makes failures easy to localize, and lets me swap or improve one
stage without touching the others.

**3. What happens to a disqualified lead?**
The Sales Agent's conditional edge routes straight to the Reporting Agent,
skipping CRM and Communication entirely — no wasted CRM writes or outreach
drafts for leads that don't qualify.

**4. How do you prevent the same lead from starting two pipeline runs?**
Redis `SET NX` on an idempotency key (default `{email}:{company}`, or a
caller-supplied key). The first caller "claims" the key; subsequent
duplicate calls return the existing run instead of starting a new one.

**5. What's actually stored in the database?**
Three tables: `lead_runs` (one row per run, full state JSON snapshot),
`agent_steps` (audit trail hooks per agent execution), and `reports` (final
Reporting Agent output). See `docs/database-schema.md`.

**6. Why is the Reporting Agent not an LLM call?**
It's pure assembly from already-validated structured outputs of the prior
four agents — an LLM call would add cost and non-determinism for a task
that's really just formatting, so I kept it deterministic.

**7. How would a sales manager actually approve a CRM write?**
Call `POST /api/v1/runs/{run_id}/approve/crm` (or the equivalent MCP tool).
That resumes the paused LangGraph run past its `interrupt_before` point.

**8. What's the difference between the API key and the webhook signature?**
`X-API-Key` authenticates a caller (constant-time compare against a static
key) on the REST endpoints. `X-Signature-256` on the n8n webhook is an
HMAC-SHA256 over the raw body — it proves the payload wasn't tampered with
in transit, not who's calling.

**9. Why include both a REST API and an MCP server for the same pipeline?**
Different consumers want different integration surfaces — a human-built
frontend or n8n wants REST; an LLM-driven client (Claude Desktop, another
agent) wants MCP tools. Both call the identical `PipelineService`, so
there's one source of truth regardless of entry point.

**10. What would you build next if you had another week?**
A persistent LangGraph checkpointer (Postgres-backed instead of in-memory)
so paused approvals survive a restart — that's the biggest honest gap in v1.

## Architecture Questions

**11. Why LangGraph instead of a plain Python function chain?**
Genuine conditional branching (disqualified vs. qualified) and genuine
wait-states (two human approval points) map directly onto LangGraph's
conditional edges and `interrupt_before` — a hand-rolled state machine would
be reinventing that.

**12. Why a single shared `PipelineState` instead of passing objects between functions?**
It gives one persistable, auditable snapshot of the entire run
(`LeadRun.state`), and namespacing by agent (`research`, `sales`, etc.)
avoids field collisions while keeping each agent's dependency on upstream
data explicit.

**13. Why Pydantic schemas as the "single source of truth"?**
The same model defines both the JSON schema handed to the LLM for forced
structured output and the validation applied to whatever comes back — so
the prompt contract and the runtime contract can't drift apart.

**14. Why the adapter pattern for CRM/research/notify?**
So swapping HubSpot for GoHighLevel, or a real search API for a stub, is a
one-line config change (`CRM_PROVIDER=...`) with zero changes to agent
logic.

**15. Why does the CRM Agent not use an LLM?**
Upserting a contact is a deterministic API call once the Sales Agent has
already produced the score/tier/tags — there's no ambiguity for an LLM to
resolve at that step.

**16. How does the MCP server relate to the FastAPI app?**
They're separate processes/entrypoints, but both instantiate the same
`PipelineService`, so behavior (idempotency, persistence, approval gates) is
identical regardless of which one a caller uses.

**17. Why Streamable HTTP instead of stdio for the MCP server?**
This service is meant to run long-lived, the same way the REST API does —
stdio is better suited to short-lived, locally-spawned MCP servers.

**18. How would you scale this horizontally?**
The API layer is stateless (all state lives in Postgres/Redis), so it can
run as multiple replicas behind a load balancer. The current gap is
`MemorySaver` for LangGraph checkpoints, which is in-process — that would
need to become a shared/persistent checkpointer first.

**19. Why SQLAlchemy 2.0 async instead of a sync ORM?**
FastAPI's request handling is async end-to-end; using a sync ORM would block
the event loop under load. `asyncpg` + SQLAlchemy 2.0's async API keeps the
whole request path non-blocking.

**20. Why is `create_all` used instead of Alembic in v1?**
Convenience for local development. Alembic is already in
`requirements.txt` and documented as a required step before any production
deploy (`docs/deployment.md`) — I didn't want to claim migration discipline
I hadn't actually wired up.

## AI / Automation Questions

**21. How do you force structured output from Claude vs. OpenAI?**
Anthropic: a single tool matching the Pydantic model's JSON schema, with
`tool_choice` forcing that exact tool. OpenAI: `response_format` with
`json_schema` and `strict: true`. Both paths return the same validated
Pydantic instance to the caller.

**22. How do you control hallucination in the Research Agent?**
The system prompt explicitly instructs the model to say "unknown" rather
than invent facts, and to set a `confidence` field honestly — combined with
schema validation, this bounds the blast radius of a bad research pass to a
low-confidence brief the Sales Agent (and eventually a human) can discount.

**23. What stops a sales pitch from making up client results or stats?**
The communication system prompt explicitly forbids fabricated case studies,
client names, or statistics, and every draft requires human approval before
sending regardless.

**24. How would you evaluate agent output quality, not just schema validity?**
Not yet automated in v1 — the honest answer is the human approval gates are
the current quality backstop. A future eval harness would need labeled
example leads with expected tier/score ranges to regression-test against.

**25. Why not let one "orchestrator" agent decide which agent runs next?**
The business process here is well-defined and doesn't benefit from an LLM
re-deciding it at runtime — that would add cost and non-determinism without
adding value, so the routing is fixed by the graph topology instead.

**26. How does n8n fit into an "AI agent" architecture?**
n8n handles the deterministic parts (receiving a form webhook, normalizing
the payload, routing success/failure notifications) and defers the actual
AI reasoning to this service via a signed HTTP call — it's the automation
layer, not the agent layer.

**27. What's your approach to prompt injection from research material?**
Treat all ingested text as untrusted data, not instructions — the system
prompt says so explicitly, and because output is always forced structured
JSON against a fixed schema, there's no general tool-execution loop for
injected text to hijack even if the model were tricked.

**28. Why not give agents a shared tool belt (ReAct-style)?**
Because the sequence of steps is known in advance — it's a business
process, not open-ended research. A fixed graph with one adapter per node is
more predictable, cheaper, and easier to test than an agent deciding what to
call.

**29. How do you keep LLM costs predictable?**
Three LLM calls per run maximum (Research, Sales, Communication), each with
a bounded `max_tokens` and forced structured output (which tends to reduce
verbose, costly rambling compared to open-ended generation).

**30. What would change if you swapped in a different LLM provider entirely (e.g. Gemini)?**
Add a new `LLMProvider` implementation in `app/llm/`, register it in
`app/llm/factory.py`, and set `LLM_PROVIDER` — no agent code changes needed,
because agents depend only on the `LLMProvider` interface's
`generate_structured` method.

## Security Questions

**31. How are secrets protected in this codebase?**
Nothing is hardcoded; all secrets come from environment variables via
Pydantic Settings, `.env` is gitignored, and only `.env.example` (empty
placeholders) is committed.

**32. How is the API key checked, and why does it matter that it's constant-time?**
`hmac.compare_digest` in `app/auth.py` — a naive `==` comparison on strings
leaks timing information proportional to how many leading characters match,
which is a real (if narrow) side-channel; constant-time comparison closes
that.

**33. How do you verify the n8n webhook wasn't tampered with?**
HMAC-SHA256 over the raw request body using a shared secret
(`N8N_WEBHOOK_SECRET`), compared with `hmac.compare_digest` — see
`app/webhooks.py`.

**34. What's your rate limiting strategy?**
Per-IP via `slowapi`, default 60/minute, configurable via
`RATE_LIMIT_PER_MINUTE` — applied at the router level on the run-creation
endpoint.

**35. What's the biggest security gap you'd flag to a reviewer?**
The MCP server has no auth layer of its own in v1 — it assumes it's running
behind a private network boundary or gateway auth. I documented this
explicitly in `docs/security.md` rather than glossing over it.

## Failure / Scalability Questions

**36. What happens if the LLM API call fails mid-pipeline?**
The exception propagates up to `PipelineService.start_run`'s try/except,
which persists the run as `status=failed` with the error message — it
doesn't silently vanish or leave a run stuck in an ambiguous state.

**37. What happens if the CRM API is down?**
The HubSpot/GoHighLevel adapters retry transient network failures with
exponential backoff via `tenacity`, scoped only to `httpx.TransportError` —
application-level errors (4xx) are not blindly retried.

**38. What happens on a duplicate webhook delivery (n8n retry)?**
Redis idempotency absorbs it — the second delivery with the same
idempotency key returns the existing run rather than creating a duplicate
or re-running agents.

**39. How would this scale to thousands of leads per hour?**
The API layer scales horizontally (stateless, Postgres/Redis-backed). The
current bottleneck would be LLM API rate limits and the in-process
`MemorySaver` checkpointer — the latter would need to become a shared,
persistent checkpointer (e.g. `PostgresSaver`) to support multiple API
replicas safely resuming the same paused run.

**40. What's your plan if a paused run (awaiting approval) never gets approved?**
Not automated in v1 — there's no TTL/expiry job for stale pending
approvals. That's a listed gap; a production version would add a scheduled
job to flag or auto-expire runs stuck in an approval state past some
threshold.
