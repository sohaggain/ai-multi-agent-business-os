# Testing Strategy

## Levels

| Level | Location | What it covers |
|---|---|---|
| Unit — schemas | `tests/unit/test_schemas.py` | Pydantic validation boundaries (score ranges, email format, defaults) |
| Unit — agents | `tests/unit/test_agents.py` | Each agent function in isolation, driven by a deterministic `FakeLLMProvider` |
| Unit — CRM adapter | `tests/unit/test_crm_adapters.py` | HubSpot adapter against `respx`-mocked HTTP (create + 409-duplicate paths) |
| Unit — idempotency | `tests/unit/test_idempotency.py` | Redis `SET NX` semantics via `fakeredis`, no real Redis needed |
| Unit — webhooks | `tests/unit/test_webhooks.py` | HMAC signature accept/reject paths |
| Integration — graph | `tests/integration/test_graph_routing.py` | Full LangGraph execution: disqualified-lead routing, human-approval interrupts/resume |

## Offline-Safe By Design

No test requires a real API key, real network access, or a running Postgres
instance:

- LLM calls are replaced by `FakeLLMProvider` (`tests/conftest.py`), which
  returns canned, schema-valid responses per output model.
- CRM calls either use `FakeCrmAdapter` (in-memory) or `respx`-mocked HTTP
  for the HubSpot adapter — no real HubSpot account needed.
- Redis is replaced by `fakeredis.aioredis.FakeRedis`.
- The research source uses `StaticResearchSource`, which returns intake
  notes verbatim instead of calling a real search API.

## Running Tests

```bash
pip install -r requirements-dev.txt
pytest                      # full suite
pytest tests/unit           # unit only
pytest -k test_crm_adapters # single file
pytest -v --maxfail=1        # verbose, stop on first failure
```

## What's Intentionally NOT Covered in v1

- **True end-to-end tests against a real Postgres instance** (`PipelineService`
  with a live DB) are not included — they require a running database and are
  better suited to a separate `e2e` CI job against Docker Compose rather than
  the default offline suite. `docker-compose.yml` is ready for this.
- **AI evaluation of output *quality*** (as opposed to schema validity) —
  e.g. "is this pitch angle actually good" — is a judgment call best made by
  a human reviewer via the approval gates in v1, not an automated eval suite.
  See README Future Improvements.
- **Load/performance testing** is not included; see `docs/deployment.md` for
  scaling notes.

## Local DB Testing (Optional)

Run the full stack and hit the real REST API by hand:

```bash
docker compose up -d postgres redis
uvicorn app.main:app --app-dir src --reload
# then use examples/requests.http
```
