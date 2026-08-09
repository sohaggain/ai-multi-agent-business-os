# Setup Guide

## Prerequisites

- Python 3.12+
- Docker + Docker Compose (for Postgres/Redis, or the whole stack)
- An Anthropic or OpenAI API key (for real LLM calls — not required to run tests)
- Optional: HubSpot or GoHighLevel credentials (CRM_PROVIDER defaults to `fake`, no credentials needed for local dev)

## 1. Clone and install

```bash
git clone https://github.com/sohaggain/ai-multi-agent-business-os.git
cd ai-multi-agent-business-os
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
```

## 2. Configure environment

```bash
cp .env.example .env
```

Minimum for local development (everything else can stay blank):
```env
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...
CRM_PROVIDER=fake
API_KEY=any-local-dev-value
N8N_WEBHOOK_SECRET=any-local-dev-value
```

## 3. Start Postgres and Redis

```bash
docker compose up -d postgres redis
```

## 4. Run the API

```bash
uvicorn app.main:app --app-dir src --reload
```

Visit `http://localhost:8000/docs` for interactive API docs.

## 5. Run the MCP server (optional, separate process)

```bash
python -m app.mcp.server
```

## 6. Run the full stack via Docker Compose

```bash
docker compose up --build
```

## 7. Try it

See `examples/requests.http` for ready-to-run sample requests (works with
the VS Code REST Client extension or any `.http` file runner), or:

```bash
curl -X POST http://localhost:8000/api/v1/runs \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"company_name":"Acme Logistics","contact_name":"Jordan Rivera","contact_email":"jordan@acmelogistics.com"}'
```

## Troubleshooting setup issues

See `docs/troubleshooting.md`.
