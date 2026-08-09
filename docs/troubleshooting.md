# Troubleshooting

## `RuntimeError: ANTHROPIC_API_KEY is required when LLM_PROVIDER=anthropic`

You started the API without a real LLM key. Either set `ANTHROPIC_API_KEY`
(or switch `LLM_PROVIDER=openai` and set `OPENAI_API_KEY`), or, if you're
just exploring the API surface, note that any endpoint that reaches an agent
node will fail without a real key — the offline test suite is the way to
exercise agent logic without one.

## `401 Unauthorized` on `/api/v1/runs`

Missing or wrong `X-API-Key` header. Check it matches `API_KEY` in your `.env`.

## `401 Unauthorized` on the n8n webhook endpoint

The `X-Signature-256` header must be `HMAC-SHA256(N8N_WEBHOOK_SECRET, raw_body)`,
**not** the `API_KEY`. See `app/webhooks.py` and the n8n workflow's
"Trigger Agent Pipeline" node notes in `workflows/n8n-lead-intake-workflow.json`.

## A run seems "stuck" at `awaiting_crm_approval` or `awaiting_outreach_approval`

This is expected behavior, not a bug — `REQUIRE_APPROVAL_FOR_CRM_WRITE` and
`REQUIRE_APPROVAL_FOR_OUTREACH` default to `true`. Call the corresponding
`POST /api/v1/runs/{run_id}/approve/crm` or `.../approve/outreach` endpoint
to resume the graph. To disable a gate entirely (not recommended for
production), set the corresponding flag to `false` in `.env`.

## `pip install` or `pytest` fails in this sandbox

This repository was built in a network-isolated development sandbox that
cannot run `pip install` or execute `pytest`. Every Python file was verified
with `python -m py_compile` for syntax correctness, but **you must run the
test suite locally** (`pip install -r requirements-dev.txt && pytest`)
before relying on or deploying this code.

## Duplicate leads creating duplicate runs

Check the `idempotency_key` being sent. By default it's
`{contact_email}:{company_name}`; if you're seeing duplicates, you're likely
sending genuinely different values for one of those fields (e.g. slightly
different email casing) between requests — pass an explicit
`idempotency_key` from your upstream system if you need stronger guarantees.

## LangGraph `ainvoke(None, config=...)` isn't resuming past the interrupt

Make sure you're passing the **same `thread_id`** (`run_id`) used in the
original `ainvoke` call — the `MemorySaver` checkpointer keys state by
`thread_id`, and a mismatched id will look like a fresh run instead of a
resume. Note also that `MemorySaver` is in-process only; if you restart the
API process between starting a run and approving it, the checkpoint is lost.
Swapping in a persistent checkpointer (e.g. `PostgresSaver`) is listed under
Future Improvements.
