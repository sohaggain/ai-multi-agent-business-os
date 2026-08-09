"""Structured output contract for the Reporting Agent."""
from pydantic import BaseModel, Field


class PipelineReport(BaseModel):
    run_id: str
    company_name: str
    lead_score: int
    tier: str
    summary: str = Field(..., description="Executive summary of the full pipeline run")
    recommended_next_action: str
    crm_synced: bool
    outreach_drafted: bool
    key_signals: list[str] = Field(default_factory=list)
