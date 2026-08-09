# Architecture

## Overview

The AI Multi-Agent Business Operating System runs a fixed 5-agent pipeline
over every inbound lead: **Research → Sales → CRM → Communication → Reporting**.
The pipeline is implemented as a LangGraph `StateGraph`, exposed to the
outside world through three entrypoints that all funnel into the same
`PipelineService`:

1. **REST API** (FastAPI) — for direct integration and manual triggering.
2. **Signed webhook** — for n8n-driven automation (e.g. website form submissions).
3. **MCP server** — so any MCP-compatible client (Claude Desktop, another
   agent orchestrator) can drive the same pipeline as tools.

## High-Level Diagram

```mermaid
flowchart LR
    User[Website Form / CRM Event] --> N8N[n8n Workflow]
    N8N -- signed webhook --> API[FastAPI]
    Client[REST Client] --> API
    MCPClient[MCP Client] --> MCP[MCP Server]
    API --> Service[PipelineService]
    MCP --> Service
    Service --> Graph[LangGraph: 5-Agent Pipeline]
    Graph --> LLM[Claude / OpenAI]
    Graph --> CRM[HubSpot / GoHighLevel / Fake]
    Graph --> Notify[Slack / SMTP]
    Graph --> Research[Web Search Source]
    Service --> DB[(PostgreSQL)]
    Service --> Redis[(Redis - idempotency + checkpoints)]
```

## Pipeline Flow

```mermaid
flowchart TD
    Start([Lead Intake]) --> R[Research Agent]
    R --> S[Sales Agent]
    S -->|disqualified| Rep[Reporting Agent]
    S -->|qualified| Gate1{{Human approval:\nCRM write}}
    Gate1 --> C[CRM Agent]
    C --> Comm[Communication Agent\ndrafts outreach]
    Comm --> Gate2{{Human approval:\nsend outreach}}
    Gate2 --> Send[Send Outreach]
    Send --> Rep
    Rep --> End([Report stored])
```

## Component Responsibilities

| Component | Responsibility |
|---|---|
| `app.agents.graph` | Defines the LangGraph state machine, conditional routing, and human-in-the-loop interrupts |
| `app.agents.*_agent` | One module per agent; pure functions over `PipelineState` |
| `app.llm.*` | Vendor-agnostic structured-output LLM calls (Anthropic tool-calling / OpenAI json_schema) |
| `app.adapters.crm.*` | Swappable CRM integrations behind a common `CrmAdapter` interface |
| `app.adapters.research.*` | Swappable research/search sources behind `ResearchSource` |
| `app.adapters.notify.*` | Swappable outreach channels (Slack, SMTP) behind `NotifyAdapter` |
| `app.services.pipeline_service` | Coordinates graph execution with DB persistence and Redis idempotency |
| `app.db.models` | SQLAlchemy models: `LeadRun`, `AgentStep`, `Report` |
| `app.mcp.server` | MCP tool wrappers around `PipelineService` |
| `app.routers.*` | FastAPI HTTP surface: run management, approvals, signed webhook intake |

## Why LangGraph (and not a simpler chain)

The pipeline has genuine branching (disqualified leads skip CRM/Communication)
and genuine wait-states (human approval before CRM write and before sending
outreach). LangGraph's `StateGraph` with `interrupt_before` models both
directly, with the graph's own checkpointer handling the pause/resume
semantics — rather than hand-rolling a state machine in application code.

## Why a shared `PipelineState`

All five agents read/write a single `TypedDict` state object with namespaced
keys (`research`, `sales`, `crm`, `communication`, `report`). This keeps
agents decoupled — each only needs to know the shape of the upstream keys it
reads — and gives a complete, inspectable audit trail: `LeadRun.state` is the
literal snapshot of what every agent saw and produced.

## Assumptions

- One lead = one pipeline run. Bulk/batch lead import is out of scope for v1
  (see `docs/troubleshooting.md` and the README's Limitations section).
- The Reporting Agent is deterministic (no LLM call) — it assembles the
  report directly from prior agents' structured output, which is cheaper and
  more auditable than another LLM call for a task that's really just
  formatting.
- Research quality depends entirely on the configured `ResearchSource`. In
  development, `StaticResearchSource` is used (no external API key required);
  in staging/production, a real search provider (e.g. Tavily) should be wired
  in via `TAVILY_API_KEY`.
