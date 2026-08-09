"""Integration test: the LangGraph pipeline itself, including conditional
routing around disqualified leads and human-in-the-loop interrupts.
Uses fakes for LLM/CRM/notify/research so it runs fully offline."""
import pytest

from app.adapters.notify.base import NotifyAdapter
from app.agents.graph import build_graph
from app.agents.state import new_state
from app.config import Settings


class NoopNotifier(NotifyAdapter):
    async def send(self, draft, to: str) -> dict:
        return {"status": "sent", "to": to}


@pytest.mark.asyncio
async def test_disqualified_lead_skips_crm_and_communication(
    disqualifying_llm, fake_crm, static_research_source, sample_lead
):
    settings = Settings(require_approval_for_crm_write=False, require_approval_for_outreach=False)
    graph = build_graph(disqualifying_llm, static_research_source, fake_crm, NoopNotifier(), settings)

    config = {"configurable": {"thread_id": "graph-test-1"}}
    result = await graph.ainvoke(new_state(sample_lead, "graph-test-1"), config=config)

    assert result["disqualified"] is True
    assert result["crm"] is None
    assert result["communication"] is None
    assert result["report"]["recommended_next_action"].startswith("No further action")


@pytest.mark.asyncio
async def test_qualified_lead_pauses_for_crm_approval(
    fake_llm, fake_crm, static_research_source, sample_lead
):
    settings = Settings(require_approval_for_crm_write=True, require_approval_for_outreach=True)
    graph = build_graph(fake_llm, static_research_source, fake_crm, NoopNotifier(), settings)

    config = {"configurable": {"thread_id": "graph-test-2"}}
    result = await graph.ainvoke(new_state(sample_lead, "graph-test-2"), config=config)

    # Graph should have stopped BEFORE crm_agent, awaiting human approval.
    assert result["sales"]["tier"] == "hot"
    assert result["crm"] is None

    # Resume after "approval" (no state mutation needed here; the interrupt
    # simply pauses before crm_agent and resumes on the next ainvoke(None, ...)).
    resumed = await graph.ainvoke(None, config=config)
    assert resumed["crm"] is not None
    assert resumed["crm"]["synced"] is True
    # Now paused again before send_outreach, awaiting outreach approval.
    assert resumed["communication"] is not None
