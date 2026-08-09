# Changelog

All notable changes to this project are documented here.
Format based on [Keep a Changelog](https://keepachangelog.com/).

## [1.0.0] - 2026-08-09

### Added
- Initial release: 5-agent LangGraph pipeline (Research, Sales, CRM, Communication, Reporting).
- Vendor-agnostic LLM layer (Anthropic forced tool-calling, OpenAI json_schema strict mode).
- CRM adapters: HubSpot, GoHighLevel, in-memory Fake (default for local dev/tests).
- Redis-backed idempotency for webhook and API-triggered runs.
- HMAC-SHA256 signed n8n webhook intake endpoint.
- Human-in-the-loop approval gates before CRM write and before outreach send, implemented
  via LangGraph `interrupt_before` + a PostgreSQL-backed checkpoint of pipeline state.
- MCP server exposing the same pipeline as tools for any MCP-compatible client.
- Offline-safe pytest suite (unit + integration), Docker/Compose, GitHub Actions CI.
