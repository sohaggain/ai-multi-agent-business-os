"""Unit tests: Pydantic schema validation boundaries."""
import pytest
from pydantic import ValidationError

from app.schemas.lead import LeadIntake
from app.schemas.sales import QualificationTier, SalesAssessment


def test_lead_intake_requires_valid_email():
    with pytest.raises(ValidationError):
        LeadIntake(company_name="Acme", contact_name="Jordan", contact_email="not-an-email")


def test_lead_intake_defaults_source_to_manual():
    lead = LeadIntake(company_name="Acme", contact_name="Jordan", contact_email="j@acme.com")
    assert lead.source == "manual"


def test_sales_assessment_score_bounds():
    with pytest.raises(ValidationError):
        SalesAssessment(
            tier=QualificationTier.HOT,
            score=150,
            reasoning="x",
            recommended_pitch_angle="x",
        )


def test_sales_assessment_valid():
    assessment = SalesAssessment(
        tier=QualificationTier.WARM,
        score=60,
        reasoning="Some fit, no urgent trigger.",
        recommended_pitch_angle="Efficiency angle.",
    )
    assert assessment.tier == QualificationTier.WARM
