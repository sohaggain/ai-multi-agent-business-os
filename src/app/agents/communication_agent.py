"""Communication Agent: drafts (and, once approved, sends) outreach based on
the sales assessment and research brief."""
from pathlib import Path

from app.adapters.notify.base import NotifyAdapter
from app.agents.state import PipelineState
from app.llm.base import LLMProvider
from app.schemas.communication import OutreachDraft

PROMPT_PATH = Path(__file__).resolve().parents[3] / "prompts" / "communication_prompt.txt"


async def run_communication_agent(state: PipelineState, llm: LLMProvider) -> PipelineState:
    lead = state["lead"]
    research = state["research"]
    sales = state["sales"]

    system_prompt = PROMPT_PATH.read_text()
    user_prompt = (
        f"Contact: {lead['contact_name']} at {lead['company_name']}\n"
        f"Pitch angle: {sales['recommended_pitch_angle']}\n"
        f"Key research signals: {research['signals']}\n"
        f"Pain points: {research['pain_points']}\n"
    )

    draft: OutreachDraft = await llm.generate_structured(system_prompt, user_prompt, OutreachDraft)
    state["communication"] = draft.model_dump(mode="json")
    return state


async def send_outreach(state: PipelineState, notifier: NotifyAdapter) -> PipelineState:
    """Called only after human approval. Sends the previously drafted message."""
    lead = state["lead"]
    draft = OutreachDraft.model_validate(state["communication"])
    await notifier.send(draft, to=lead["contact_email"])
    return state
