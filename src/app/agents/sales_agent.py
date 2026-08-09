"""Sales Agent: qualifies the lead against the research brief and produces
a SalesAssessment (tier, score, pitch angle)."""
from pathlib import Path

from app.agents.state import PipelineState
from app.llm.base import LLMProvider
from app.schemas.sales import QualificationTier, SalesAssessment

PROMPT_PATH = Path(__file__).resolve().parents[3] / "prompts" / "sales_prompt.txt"


async def run_sales_agent(state: PipelineState, llm: LLMProvider) -> PipelineState:
    lead = state["lead"]
    research = state["research"]

    system_prompt = PROMPT_PATH.read_text()
    user_prompt = (
        f"Lead: {lead['contact_name']} at {lead['company_name']}\n"
        f"Research brief: {research}\n"
    )

    assessment: SalesAssessment = await llm.generate_structured(
        system_prompt, user_prompt, SalesAssessment
    )
    state["sales"] = assessment.model_dump(mode="json")
    state["disqualified"] = assessment.tier == QualificationTier.DISQUALIFIED
    return state
