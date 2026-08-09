"""CRM Agent: upserts the qualified lead into the configured CRM.

Gated behind human approval when settings.require_approval_for_crm_write
is True (default) — the graph will not reach this node until an operator
approves via POST /api/v1/runs/{run_id}/approve/crm.
"""
from app.adapters.crm.base import CrmAdapter
from app.agents.state import PipelineState
from app.schemas.crm import CrmContactPayload


async def run_crm_agent(state: PipelineState, crm: CrmAdapter) -> PipelineState:
    lead = state["lead"]
    sales = state["sales"]

    payload = CrmContactPayload(
        company_name=lead["company_name"],
        contact_name=lead["contact_name"],
        contact_email=lead["contact_email"],
        contact_phone=lead.get("contact_phone"),
        lead_score=sales["score"],
        tier=sales["tier"],
        tags=["ai-agent-pipeline", sales["tier"]],
        notes=sales.get("reasoning"),
    )
    result = await crm.upsert_contact(payload)
    state["crm"] = result.model_dump(mode="json")
    return state
