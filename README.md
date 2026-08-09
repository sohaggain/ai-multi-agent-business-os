# AI Multi-Agent Business Operating System

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-teal)
![LangGraph](https://img.shields.io/badge/LangGraph-0.2-purple)
![Docker](https://img.shields.io/badge/Docker-ready-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Deployment%20Ready-brightgreen)

A production-oriented, 5-agent LangGraph pipeline — **Research → Sales → CRM
→ Communication → Reporting** — that turns a raw inbound lead into a
qualified, CRM-synced, outreach-ready opportunity, with human approval gates
before any external system is touched. Exposed over REST, a signed n8n
webhook, and MCP.

> **Deployment status:** Deployment Ready. Not deployed to a live URL. No
> screenshots, demo video, or live demo exist yet — see the plans below for
> exactly what will be captured after implementation is run against a real
> environment.

## Table of Contents

- [Project Overview](#project-overview)
- [Business Problem](#business-problem)
- [Solution](#solution)
- [Key Features](#key-features)
- [Use Cases](#use-cases)
- [System Architecture](#system-architecture)
- [Workflow](#workflow)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Environment Variables](#environment-variables)
- [API Documentation](#api-documentation)
- [Agent Architecture](#agent-architecture)
- [MCP Architecture](#mcp-architecture)
- [Automation Workflow (n8n)](#automation-workflow-n8n)
- [Testing](#testing)
- [Security](#security)
- [Error Handling](#error-handling)
- [Cost Considerations](#cost-considerations)
- [Limitations](#limitations)
- [Future Improvements](#future-improvements)
- [Screenshots](#screenshots)
- [Demo Video](#demo-video)
- [Live Demo](#live-demo)
- [Author](#author)
- [License](#license)

## Project Overview

This is Project 37 in a numbered portfolio series of production-grade AI
automation systems. It demonstrates a proper multi-agent architecture using
LangGraph — with real state management, conditional routing, and
human-in-the-loop guardrails — rather than a single long prompt pretending
to be "agents."

## Business Problem

Sales teams manually repeat the same sequence for every inbound lead:
research the company, decide if it's worth pursuing, log it in the CRM,
draft outreach, and report on what happened. This is slow, inconsistent
between reps, and easy to let slip when volume increases.

## Solution

A fixed, auditable 5-agent pipeline automates the repeatable parts of that
sequence while keeping a human in control of anything that touches an
external system (CRM writes, outreach sends). Every run is fully logged and
queryable.

## Key Features

- **5 specialized agents**, each with a single responsibility and a strict
  Pydantic output contract — no free-text hand-offs between agents.
- **Conditional routing**: disqualified leads skip CRM/Communication and go
  straight to reporting, so no time is wasted qualifying a lead that isn't
  worth pursuing.
- **Human-in-the-loop guardrails**: CRM writes and outreach sends are gated
  behind explicit approval by default (configurable).
- **Vendor-agnostic LLM layer**: switch between Anthropic Claude
  (forced tool-calling) and OpenAI (`json_schema` strict mode) via one
  environment variable.
- **Swappable CRM adapters**: HubSpot, GoHighLevel, or an in-memory Fake
  adapter for local dev/demos — all behind one interface.
- **Idempotent by design**: Redis `SET NX` prevents duplicate runs from
  webhook retries or double form submissions.
- **Three entrypoints, one pipeline**: REST API, signed n8n webhook, and MCP
  server all call the same `PipelineService`.

## Use Cases

- A B2B SaaS company auto-qualifying leads from its website contact form.
- An agency (like AI Smart Galaxy) offering "AI lead qualification" as a
  productized service on top of a client's existing CRM.
- A sales team wanting a consistent, logged research+pitch-angle brief for
  every lead before a human rep ever touches it.

## System Architecture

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
    Service --> DB[(PostgreSQL)]
    Service --> Redis[(Redis)]
```

Full architecture detail, including the pipeline flow diagram with human
approval gates: [`docs/architecture.md`](docs/architecture.md).

## Workflow

```text
Lead Intake
   ↓
Research Agent      → ResearchBrief (company summary, signals, pain points)
   ↓
Sales Agent         → SalesAssessment (tier, score, pitch angle)
   ↓ (disqualified? → skip to Reporting)
[Human approval: CRM write]
   ↓
CRM Agent            → upsert contact in HubSpot / GoHighLevel / Fake
   ↓
Communication Agent  → OutreachDraft (never sent without approval)
   ↓
[Human approval: send outreach]
   ↓
Reporting Agent       → PipelineReport (stored, queryable)
```

## Tech Stack

**Language:** Python 3.12
**Backend:** FastAPI, Pydantic v2, SQLAlchemy 2.0 (async), Alembic
**AI:** Anthropic Claude (forced tool-calling), OpenAI (`json_schema` strict mode)
**AI Engineering:** LangGraph (StateGraph, conditional edges, `interrupt_before`), MCP (`mcp` Python SDK, Streamable HTTP)
**Automation:** n8n (signed webhook workflow, exported JSON included)
**Database:** PostgreSQL 16, Redis 7
**APIs / Integrations:** HubSpot, GoHighLevel, Slack, SMTP
**Cloud / DevOps:** Docker, Docker Compose, GitHub Actions CI
**Security:** HMAC-SHA256 webhook verification, constant-time API key auth, `slowapi` rate limiting
**Monitoring:** `structlog` JSON logging

## Project Structure

```text
ai-multi-agent-business-os/
├── src/app/
│   ├── main.py                 # FastAPI app
│   ├── config.py                # Settings (env-driven)
│   ├── agents/                  # The 5 agents + LangGraph graph + shared state
│   ├── llm/                     # Vendor-agnostic LLM layer (Anthropic/OpenAI)
│   ├── adapters/crm|research|notify/  # Swappable integration adapters
│   ├── services/pipeline_service.py   # Orchestrates graph + DB + Redis
│   ├── mcp/server.py            # MCP server exposing the pipeline as tools
│   ├── db/                      # SQLAlchemy models + session
│   └── routers/                 # REST endpoints (runs, approvals, webhook)
├── tests/{unit,integration}/    # Offline-safe pytest suite
├── prompts/                     # System prompts per agent
├── workflows/                   # n8n workflow export (no credentials)
├── docs/                        # Architecture, API, security, deployment, etc.
├── examples/requests.http       # Ready-to-run sample requests
├── docker/, docker-compose.yml  # Containerization
└── .github/workflows/ci.yml     # Lint, type-check, test, docker build
```

## Installation

Full walkthrough: [`docs/setup.md`](docs/setup.md). Quick version:

```bash
git clone https://github.com/sohaggain/ai-multi-agent-business-os.git
cd ai-multi-agent-business-os
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env   # fill in ANTHROPIC_API_KEY at minimum
docker compose up -d postgres redis
uvicorn app.main:app --app-dir src --reload
```

## Prerequisites

- Python 3.12+, Docker + Docker Compose
- An Anthropic or OpenAI API key for real agent runs (not required to run the offline test suite)
- Optional: HubSpot / GoHighLevel / Slack credentials (defaults to a fake, in-memory CRM adapter)

## Environment Variables

See [`.env.example`](.env.example) for the full list with comments. Key ones:

| Variable | Purpose |
|---|---|
| `LLM_PROVIDER` | `anthropic` or `openai` |
| `CRM_PROVIDER` | `hubspot`, `gohighlevel`, or `fake` (default) |
| `API_KEY` | Static key required on `X-API-Key` header |
| `N8N_WEBHOOK_SECRET` | HMAC secret for the signed n8n webhook |
| `REQUIRE_APPROVAL_FOR_CRM_WRITE` / `REQUIRE_APPROVAL_FOR_OUTREACH` | Human-in-the-loop gates (default `true`) |

Never commit real values — only `.env.example` is tracked.

## API Documentation

Full endpoint-by-endpoint reference: [`docs/api.md`](docs/api.md). Interactive
Swagger UI is auto-generated at `/docs` once the service is running.

## Agent Architecture

Roles, state, memory, planning, handoff, and guardrails for all 5 agents:
[`docs/agent-architecture.md`](docs/agent-architecture.md).

## MCP Architecture

Tools exposed, transport choice, and security model:
[`docs/mcp-architecture.md`](docs/mcp-architecture.md).

## Automation Workflow (n8n)

`workflows/n8n-lead-intake-workflow.json` — a website form webhook that
normalizes the payload, calls the signed FastAPI intake endpoint, and routes
success/failure to different Slack channels. No credentials are embedded in
the export; configure them in n8n's credential store after import.

## Testing

```bash
pip install -r requirements-dev.txt
pytest
```

Full strategy, including why the suite is 100% offline-safe:
[`docs/testing.md`](docs/testing.md).

## Security

Constant-time API key auth, HMAC-SHA256 webhook verification, rate limiting,
prompt-injection and excessive-agency mitigations, PII handling, and honestly
listed known gaps: [`docs/security.md`](docs/security.md).

## Error Handling

- CRM/notify adapters retry transient network failures with exponential
  backoff (`tenacity`), scoped to `httpx.TransportError` only — not to 4xx
  application errors.
- A failed pipeline run is persisted with `status=failed` and the exception
  message in `LeadRun.error`, rather than silently disappearing.
- Webhook signature failures return `401` without touching the pipeline.
- Duplicate webhook deliveries are absorbed by Redis idempotency, returning
  the existing run instead of creating a duplicate.

## Cost Considerations

- Three LLM calls per run (Research, Sales, Communication) using structured
  output — the Reporting Agent is deterministic and free.
- Actual per-run cost depends on your chosen model and prompt/response
  length; no fabricated benchmark numbers are provided here — measure this
  against your own account once deployed (see `docs/deployment.md`).
- CRM and Slack/SMTP calls are free or covered by existing platform
  subscriptions in most business contexts.

## Limitations

- No real-time UI/dashboard — all interaction is via API, webhook, or MCP.
- `MemorySaver` (in-process) is used for LangGraph checkpoints in v1, so a
  paused run (awaiting approval) is lost if the API process restarts before
  approval — see `docs/troubleshooting.md`.
- Research quality depends entirely on the configured `ResearchSource`; the
  default `StaticResearchSource` does not call a real search API.
- No automated LLM-output quality evaluation beyond schema validation.

## Future Improvements

- Swap `MemorySaver` for a persistent LangGraph checkpointer (e.g.
  `PostgresSaver`) so paused runs survive restarts.
- Add an MCP resource (`report://{run_id}`) and prompt template alongside
  the existing tools.
- Per-contact memory so the Sales/Communication agents can reference prior
  outreach history instead of treating every run as independent.
- Automated AI evaluation harness for agent output quality, not just schema
  validity.
- A lightweight dashboard for reviewing pending approvals instead of calling
  the approval endpoints directly.

## Screenshots

Not yet captured. Plan:

```text
docs/screenshots/01-swagger-docs.png
docs/screenshots/02-start-run-response.png
docs/screenshots/03-run-status-awaiting-approval.png
docs/screenshots/04-approve-crm-response.png
docs/screenshots/05-final-report.png
docs/screenshots/06-docker-compose-up.png
```

## Demo Video

Demo video will be added after implementation is run end-to-end against a
real Anthropic/OpenAI key and a real (or fake) CRM. Script:
[`career/demo-video-script.md`](career/demo-video-script.md).

## Live Demo

Not publicly deployed yet.

## Author

**Sohag Gain**
AI Automation Engineer | AI Agent Engineer | Founder, AI Smart Galaxy

Website: [sohaggain.com](https://sohaggain.com)
GitHub: [github.com/sohaggain](https://github.com/sohaggain)
LinkedIn: [linkedin.com/in/sohaggain](https://www.linkedin.com/in/sohaggain/)

## License

MIT — see [`LICENSE`](LICENSE). Free to use, modify, and learn from with
attribution.
