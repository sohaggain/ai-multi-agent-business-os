"""Unit tests: individual agent functions using the FakeLLMProvider."""
import pytest

from app.agents.crm_agent import run_crm_agent
from app.agents.reporting_agent import run_reporting_agent
from app.agents.research_agent import run_research_agent
from app.agents.sales_agent import run_sales_agent
from app.agents.state import new_state


@pytest.mark.asyncio
async def test_research_agent_populates_brief(fake_llm, static_research_source, sample_lead):
    state = new_state(sample_lead, run_id="run-1")
    state = await run_research_agent(state, fake_llm, static_research_source)
    assert state["research"] is not None
    assert state["research"]["industry"] == "Logistics SaaS"


@pytest.mark.asyncio
async def test_sales_agent_hot_lead_is_not_disqualified(fake_llm, static_research_source, sample_lead):
    state = new_state(sample_lead, run_id="run-2")
    state = await run_research_agent(state, fake_llm, static_research_source)
    state = await run_sales_agent(state, fake_llm)
    assert state["disqualified"] is False
    assert state["sales"]["tier"] == "hot"


@pytest.mark.asyncio
async def test_sales_agent_disqualified_lead_sets_flag(disqualifying_llm, static_research_source, sample_lead):
    state = new_state(sample_lead, run_id="run-3")
    state = await run_research_agent(state, disqualifying_llm, static_research_source)
    state = await run_sales_agent(state, disqualifying_llm)
    assert state["disqualified"] is True
    assert state["sales"]["disqualification_reason"]


@pytest.mark.asyncio
async def test_crm_agent_upserts_via_fake_adapter(fake_llm, fake_crm, static_research_source, sample_lead):
    state = new_state(sample_lead, run_id="run-4")
    state = await run_research_agent(state, fake_llm, static_research_source)
    state = await run_sales_agent(state, fake_llm)
    state = await run_crm_agent(state, fake_crm)
    assert state["crm"]["synced"] is True
    assert state["crm"]["provider"] == "fake"


@pytest.mark.asyncio
async def test_crm_agent_is_idempotent_on_same_email(fake_llm, fake_crm, static_research_source, sample_lead):
    state = new_state(sample_lead, run_id="run-5")
    state = await run_research_agent(state, fake_llm, static_research_source)
    state = await run_sales_agent(state, fake_llm)
    first = await run_crm_agent(state, fake_crm)
    second = await run_crm_agent(first, fake_crm)
    assert first["crm"]["external_contact_id"] == second["crm"]["external_contact_id"]
    assert second["crm"]["created"] is False


@pytest.mark.asyncio
async def test_reporting_agent_summarizes_disqualified_run(disqualifying_llm, static_research_source, sample_lead):
    state = new_state(sample_lead, run_id="run-6")
    state = await run_research_agent(state, disqualifying_llm, static_research_source)
    state = await run_sales_agent(state, disqualifying_llm)
    state = await run_reporting_agent(state)
    assert "disqualified" in state["report"]["summary"].lower()
    assert state["report"]["crm_synced"] is False
