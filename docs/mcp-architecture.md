# MCP Architecture

## Why expose this pipeline over MCP

The same 5-agent pipeline that FastAPI exposes over REST is also exposed as
an MCP server (`app/mcp/server.py`), so any MCP-compatible client — Claude
Desktop, another agent framework, or a custom orchestrator — can drive leads
through the pipeline as first-class tools, without needing to know this is a
FastAPI service underneath.

## Transport

**Streamable HTTP** (not stdio). This service is designed to run as a long-
lived process (it's also a web API), so Streamable HTTP is the appropriate
MCP transport — stdio is better suited to short-lived, locally-spawned
servers.

## Tools Exposed

| Tool | Purpose | Maps to |
|---|---|---|
| `start_lead_pipeline` | Kick off the pipeline for a new lead | `PipelineService.start_run` |
| `get_run_status` | Poll current status/state of a run | `LeadRun` read |
| `approve_crm_write` | Human-in-the-loop approval, gate #1 | `PipelineService.approve_crm` |
| `approve_outreach` | Human-in-the-loop approval, gate #2 | `PipelineService.approve_outreach` |
| `get_report` | Fetch the final Reporting Agent output | `Report` read |

## Resources & Prompts

v1 exposes tools only. A natural extension is an MCP **resource** for
`report://{run_id}` so clients can read a completed report without an
explicit tool call, and an MCP **prompt** template for "summarize this
quarter's lead runs" — both are listed under Future Improvements.

## Authentication & Security

- The MCP server reuses the same `PipelineService` as the REST API, which
  means it inherits the same Redis idempotency and PostgreSQL persistence —
  there is exactly one source of truth for run state regardless of entry
  point.
- Streamable HTTP deployments should sit behind the same reverse proxy /
  auth layer as the REST API (see `docs/security.md`); the MCP server itself
  does not implement its own separate auth scheme in v1, since it is
  intended to run on a private network segment or behind a gateway that
  handles authentication (e.g. mTLS or a bearer token at the proxy layer).
- No tool exposed here allows arbitrary code execution or unrestricted
  external calls — every tool maps to one narrow, previously-tested service
  method.

## Human-in-the-Loop via MCP

Because `approve_crm_write` and `approve_outreach` are explicit, separate
tools (not automatically chained), an MCP client — including a human
operator driving Claude Desktop — must take a deliberate action to move a
run past either guardrail. This mirrors the REST API's approval endpoints
exactly.
