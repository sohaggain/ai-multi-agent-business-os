"""Shared pytest fixtures. Everything here is offline-safe: no real network
calls, no real API keys required."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from app.llm.base import LLMProvider  # noqa: E402
from app.adapters.crm.fake import FakeCrmAdapter  # noqa: E402
from app.adapters.research.web_search import StaticResearchSource  # noqa: E402
from app.schemas.lead import LeadIntake  # noqa: E402
from app.schemas.research import ResearchBrief  # noqa: E402
from app.schemas.sales import QualificationTier, SalesAssessment  # noqa: E402
from app.schemas.communication import OutreachDraft  # noqa: E402


class FakeLLMProvider(LLMProvider):
    """Deterministic stand-in for AnthropicProvider/OpenAIProvider in tests.
    Returns a canned, schema-valid instance based on the requested output_model,
    so agent logic can be tested without any real LLM call."""

    def __init__(self, disqualify: bool = False):
        self.disqualify = disqualify
        self.calls: list[tuple[str, str]] = []

    async def generate_structured(self, system_prompt: str, user_prompt: str, output_model):
        self.calls.append((system_prompt, user_prompt))

        if output_model is ResearchBrief:
            return ResearchBrief(
                company_summary="A mid-size SaaS company serving logistics clients.",
                industry="Logistics SaaS",
                estimated_company_size="51-200",
                signals=[
                    {
                        "label": "Hiring AI engineers",
                        "detail": "3 open roles posted in the last month",
                        "relevance": "Indicates active AI adoption budget",
                    }
                ],
                pain_points=["Manual lead qualification", "Slow CRM data entry"],
                confidence=0.8,
            )

        if output_model is SalesAssessment:
            if self.disqualify:
                return SalesAssessment(
                    tier=QualificationTier.DISQUALIFIED,
                    score=5,
                    reasoning="Not a B2B company; no aligned pain point.",
                    recommended_pitch_angle="n/a",
                    objection_risks=[],
                    disqualification_reason="Consumer-only business model, out of ICP.",
                )
            return SalesAssessment(
                tier=QualificationTier.HOT,
                score=87,
                reasoning="Strong hiring signal plus explicit manual-process pain point.",
                recommended_pitch_angle="Automate lead qualification with AI agents.",
                objection_risks=["Budget cycle timing"],
                disqualification_reason=None,
            )

        if output_model is OutreachDraft:
            return OutreachDraft(
                channel="email",
                subject="Cutting manual lead work at {{company}}",
                body="Noticed you're hiring AI engineers - worth a 15-min call this week?",
                tone="professional",
                call_to_action="Book a 15-minute call",
                requires_human_approval=True,
            )

        raise AssertionError(f"FakeLLMProvider has no canned response for {output_model}")


@pytest.fixture
def fake_llm() -> FakeLLMProvider:
    return FakeLLMProvider()


@pytest.fixture
def disqualifying_llm() -> FakeLLMProvider:
    return FakeLLMProvider(disqualify=True)


@pytest.fixture
def fake_crm() -> FakeCrmAdapter:
    return FakeCrmAdapter()


@pytest.fixture
def static_research_source() -> StaticResearchSource:
    return StaticResearchSource()


@pytest.fixture
def sample_lead() -> LeadIntake:
    return LeadIntake(
        company_name="Acme Logistics",
        contact_name="Jordan Rivera",
        contact_email="jordan@acmelogistics.com",
        website="https://acmelogistics.example.com",
        industry="Logistics",
        notes="Inbound from website contact form.",
        source="manual",
    )
