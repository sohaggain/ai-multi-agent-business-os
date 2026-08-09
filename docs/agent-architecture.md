# Agent Architecture

## Agent Roster

| # | Agent | Input | Output contract | LLM call? |
|---|---|---|---|---|
| 1 | Research Agent | Lead intake + raw research material | `ResearchBrief` | Yes (structured) |
| 2 | Sales Agent | `ResearchBrief` | `SalesAssessment` | Yes (structured) |
| 3 | CRM Agent | `SalesAssessment` + lead | `CrmSyncResult` | No (deterministic API call) |
| 4 | Communication Agent | `SalesAssessment` + `ResearchBrief` | `OutreachDraft` | Yes (structured) |
| 5 | Reporting Agent | All prior outputs | `PipelineReport` | No (deterministic assembly) |

## Tools

Agents themselves don't call tools directly in a ReAct sense — each agent's
"tool" is the adapter injected into it (`ResearchSource`, `CrmAdapter`,
`NotifyAdapter`). This is intentional: for this pipeline, the sequence of
steps is known in advance (it's a business process, not open-ended
reasoning), so a fixed graph with per-node adapters is more predictable,
cheaper, and easier to test than giving one agent a tool belt and letting it
decide what to call. The MCP server (see `mcp-architecture.md`) is where
tool-style, model-directed invocation happens — from the *outside* of this
service.

## State

See `app/agents/state.py`. A single `PipelineState` TypedDict flows through
every node. Namespacing (`research`, `sales`, `crm`, `communication`,
`report`) prevents field collisions and makes the full run auditable as one
JSON blob (`LeadRun.state`).

## Memory

There is no long-term memory across runs in v1 — each `LeadRun` is
independent. Idempotency (same lead won't double-run) is handled at the
service layer via Redis `SET NX`, not via agent memory. A natural extension
(see README Future Improvements) is a per-contact memory store so the Sales
Agent can reference prior outreach history.

## Planning & Execution

Planning is implicit in the graph topology (fixed by us, the engineers) —
the Sales Agent's only "planning" decision is the qualification tier, which
drives the conditional edge (`route_after_sales`). This is a deliberate
choice: letting the LLM decide the *next agent to run* would add
non-determinism and cost without adding business value for a process this
well-defined.

## Handoff

Handoff between agents is just state passing — no natural-language
handoff summaries between agents, because each agent consumes the
upstream agent's *structured* output directly, not a prose summary of it.
This avoids the "lossy retelling" failure mode common in multi-agent chains.

## Human Approval (Guardrails)

Two approval gates, both configurable via `.env`:

- `REQUIRE_APPROVAL_FOR_CRM_WRITE` (default `true`) — pauses before
  `crm_agent`. A human confirms the lead should actually be written to the
  CRM before any external system is touched.
- `REQUIRE_APPROVAL_FOR_OUTREACH` (default `true`) — pauses before
  `send_outreach`. The Communication Agent may *draft* a message freely, but
  it is never sent without a human clicking approve.

Both are implemented via LangGraph's `interrupt_before`, backed by a
checkpointer keyed on `run_id` as the LangGraph `thread_id`, so resuming a
paused run after approval is a normal graph `ainvoke(None, config=...)` call
— no custom pause/resume logic needed in application code.

## Evaluation

Automated evaluation of agent output quality (beyond schema validation) is
listed under Future Improvements — v1 relies on: (a) strict Pydantic schema
validation of every LLM call, (b) the offline test suite asserting agent
*routing* behavior (disqualified vs qualified paths) against a deterministic
fake LLM, and (c) the human approval gates as the real quality backstop
before anything externally visible happens.
