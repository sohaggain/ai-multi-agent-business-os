"""Structured output contract for the Research Agent."""
from pydantic import BaseModel, Field


class CompanySignal(BaseModel):
    label: str = Field(..., description="e.g. 'Recently raised funding', 'Hiring AI engineers'")
    detail: str
    relevance: str = Field(..., description="Why this matters for a sales conversation")


class ResearchBrief(BaseModel):
    company_summary: str = Field(..., description="2-4 sentence overview of the company")
    industry: str
    estimated_company_size: str = Field(..., description="e.g. '1-10', '11-50', '51-200', 'unknown'")
    signals: list[CompanySignal] = Field(default_factory=list, max_length=6)
    pain_points: list[str] = Field(default_factory=list, max_length=6)
    confidence: float = Field(..., ge=0.0, le=1.0, description="Model's confidence in this brief")
