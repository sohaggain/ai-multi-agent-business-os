"""Shared LangGraph state passed between all five agents.

Each agent reads what it needs from state and writes its own namespaced
output back. Keeping outputs namespaced (research/sales/crm/communication/
report) avoids agents overwriting each other's fields and gives us a clean
audit trail when the state is persisted to LeadRun.state.
"""
from typing import Any, TypedDict

from app.schemas.lead import LeadIntake


class PipelineState(TypedDict, total=False):
    run_id: str
    lead: dict  # LeadIntake.model_dump()
    research: dict | None  # ResearchBrief.model_dump()
    sales: dict | None  # SalesAssessment.model_dump()
    crm: dict | None  # CrmSyncResult.model_dump()
    communication: dict | None  # OutreachDraft.model_dump()
    report: dict | None  # PipelineReport.model_dump()
    crm_approved: bool
    outreach_approved: bool
    disqualified: bool
    errors: list[str]


def new_state(lead: LeadIntake, run_id: str) -> PipelineState:
    return PipelineState(
        run_id=run_id,
        lead=lead.model_dump(mode="json"),
        research=None,
        sales=None,
        crm=None,
        communication=None,
        report=None,
        crm_approved=False,
        outreach_approved=False,
        disqualified=False,
        errors=[],
    )
