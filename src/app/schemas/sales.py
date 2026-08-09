"""Structured output contract for the Sales Agent."""
from enum import Enum

from pydantic import BaseModel, Field


class QualificationTier(str, Enum):
    HOT = "hot"
    WARM = "warm"
    COLD = "cold"
    DISQUALIFIED = "disqualified"


class SalesAssessment(BaseModel):
    tier: QualificationTier
    score: int = Field(..., ge=0, le=100)
    reasoning: str = Field(..., description="Why this score/tier was assigned")
    recommended_pitch_angle: str
    objection_risks: list[str] = Field(default_factory=list, max_length=5)
    disqualification_reason: str | None = None
