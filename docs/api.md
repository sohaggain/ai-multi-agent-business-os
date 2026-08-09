# API Reference

Base URL (local): `http://localhost:8000`
Interactive docs (FastAPI auto-generated): `http://localhost:8000/docs`

All `/api/v1/*` endpoints (except the n8n webhook) require the `X-API-Key`
header, checked via constant-time comparison against `API_KEY`.

---

## `GET /health`

Liveness check.

**Auth:** none
**Response 200:**
```json
{"status": "ok"}
```

## `GET /ready`

Readiness check.

**Auth:** none
**Response 200:**
```json
{"status": "ready"}
```

---

## `POST /api/v1/runs`

Start a new pipeline run for a lead.

**Auth:** `X-API-Key`
**Rate limit:** 60/minute per IP (configurable via `RATE_LIMIT_PER_MINUTE`)

**Request body** (`LeadIntake`):
```json
{
  "company_name": "Acme Logistics",
  "contact_name": "Jordan Rivera",
  "contact_email": "jordan@acmelogistics.com",
  "website": "https://acmelogistics.example.com",
  "industry": "Logistics",
  "notes": "Inbound from website contact form.",
  "source": "manual"
}
```

**Response 201:**
```json
{"run_id": "b6b6...", "status": "awaiting_crm_approval"}
```

**Error responses:**
- `401` — missing/invalid `X-API-Key`
- `422` — invalid body (e.g. malformed email)
- `429` — rate limit exceeded

---

## `GET /api/v1/runs/{run_id}`

Fetch current status and full state snapshot of a run.

**Auth:** `X-API-Key`
**Response 200:**
```json
{
  "run_id": "b6b6...",
  "status": "awaiting_crm_approval",
  "company_name": "Acme Logistics",
  "state": { "...": "full PipelineState" },
  "error": null
}
```
**Error responses:** `404` if `run_id` does not exist.

---

## `POST /api/v1/runs/{run_id}/approve/crm`

Human-in-the-loop approval to let the CRM Agent write the contact.
Resumes the paused LangGraph run.

**Auth:** `X-API-Key`
**Response 200:**
```json
{"run_id": "b6b6...", "status": "awaiting_outreach_approval"}
```
**Error responses:** `404` if `run_id` does not exist.

---

## `POST /api/v1/runs/{run_id}/approve/outreach`

Human-in-the-loop approval to let the Communication Agent send the
previously-drafted outreach message.

**Auth:** `X-API-Key`
**Response 200:**
```json
{"run_id": "b6b6...", "status": "completed"}
```
**Error responses:** `404` if `run_id` does not exist.

---

## `POST /api/v1/webhooks/n8n/lead-intake`

Signed webhook entrypoint for n8n. See `workflows/n8n-lead-intake-workflow.json`.

**Auth:** HMAC-SHA256 signature in `X-Signature-256`, computed over the raw
request body using `N8N_WEBHOOK_SECRET`. **Not** the `X-API-Key` header.

**Request body:** same shape as `LeadIntake`, plus optional `idempotency_key`.

**Response 201:** same shape as `POST /api/v1/runs`.

**Error responses:** `401` if the signature does not match.

---

## OpenAPI / Swagger

Because this is a FastAPI application, full interactive OpenAPI docs are
available automatically at `/docs` (Swagger UI) and `/redoc` (ReDoc) once the
service is running — these are generated from the Pydantic schemas above and
always in sync with the code.
