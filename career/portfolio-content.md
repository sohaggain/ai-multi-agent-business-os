# Portfolio Content — sohaggain.com

### Project Title
AI Multi-Agent Business Operating System

### One-line description
A 5-agent LangGraph pipeline (Research → Sales → CRM → Communication →
Reporting) that qualifies inbound leads and drafts outreach, with human
approval gates before any external system is touched.

### Problem
Sales teams manually repeat the same research → qualify → log → outreach →
report sequence for every inbound lead — slow, inconsistent, and easy to let
slip at volume.

### Solution
A fixed, auditable multi-agent pipeline automates the repeatable research,
qualification, CRM logging, and outreach drafting — while keeping a human in
control of anything that touches an external system.

### Key Features
- 5 specialized agents with strict Pydantic output contracts (no free-text hand-offs)
- Conditional routing: disqualified leads skip straight to reporting
- Human-in-the-loop approval before CRM writes and before outreach sends
- Vendor-agnostic LLM layer (Anthropic / OpenAI, one env var to switch)
- Swappable CRM adapters (HubSpot, GoHighLevel, Fake) behind one interface
- Exposed over REST, a signed n8n webhook, and MCP — one pipeline, three entrypoints

### Tech Stack
Python, FastAPI, LangGraph, MCP, PostgreSQL, Redis, n8n, Anthropic Claude, OpenAI, Docker

### Architecture Summary
LangGraph `StateGraph` orchestrates 5 agent nodes with conditional edges and
`interrupt_before` gates for human approval. A `PipelineService` layer
coordinates graph execution with PostgreSQL persistence and Redis-backed
idempotency, and is shared identically by the REST API, the signed n8n
webhook, and the MCP server.

### Business Value
Designed to reduce manual lead research and qualification work, produce a
consistent research+pitch-angle brief for every lead, and prevent duplicate
or un-reviewed CRM writes and outreach sends.

### GitHub link
https://github.com/sohaggain/ai-multi-agent-business-os

### Live Demo
Not publicly deployed yet.

### Demo Video
To be added after implementation is run end-to-end.

### Project Category
Multi-Agent System / AI Business Automation

### Difficulty
Advanced

### Skills Demonstrated
Multi-agent orchestration (LangGraph), MCP server development, vendor-agnostic
LLM integration, CRM/webhook/automation integration, human-in-the-loop AI
system design, production API engineering (auth, rate limiting, idempotency,
structured logging).
