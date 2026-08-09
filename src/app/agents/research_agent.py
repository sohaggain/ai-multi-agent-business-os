"""Research Agent: gathers raw signals about the lead's company and produces
a structured ResearchBrief."""
from pathlib import Path

from app.adapters.research.base import ResearchSource
from app.agents.state import PipelineState
from app.llm.base import LLMProvider
from app.schemas.research import ResearchBrief

PROMPT_PATH = Path(__file__).resolve().parents[3] / "prompts" / "research_prompt.txt"


async def run_research_agent(
    state: PipelineState, llm: LLMProvider, source: ResearchSource
) -> PipelineState:
    lead = state["lead"]
    raw_notes = await source.gather(lead["company_name"], lead.get("website"))

    system_prompt = PROMPT_PATH.read_text()
    user_prompt = (
        f"Company: {lead['company_name']}\n"
        f"Website: {lead.get('website') or 'unknown'}\n"
        f"Industry (if known): {lead.get('industry') or 'unknown'}\n"
        f"Intake notes: {lead.get('notes') or 'none'}\n\n"
        f"Raw research material:\n{raw_notes}"
    )

    brief: ResearchBrief = await llm.generate_structured(system_prompt, user_prompt, ResearchBrief)
    state["research"] = brief.model_dump(mode="json")
    return state
