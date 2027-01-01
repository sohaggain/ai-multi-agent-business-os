"""LangGraph orchestration for the 5-agent pipeline.

Graph shape:

    research_agent -> sales_agent -> [disqualified?]
                                         |-- yes --> reporting_agent -> END
                                         |-- no  --> crm_agent -> communication_agent -> reporting_agent -> END

Human-in-the-loop: the graph is compiled with `interrupt_before` on
`crm_agent` and `communication_agent` whenever the corresponding
`require_approval_for_*` setting is enabled. The FastAPI approval endpoints
resume execution past the interrupt once an operator approves.
"""
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph

from app.adapters.crm.base import CrmAdapter
from app.adapters.notify.base import NotifyAdapter
from app.adapters.research.base import ResearchSource
from app.agents.communication_agent import run_communication_agent, send_outreach
from app.agents.crm_agent import run_crm_agent
from app.agents.reporting_agent import run_reporting_agent
from app.agents.research_agent import run_research_agent
from app.agents.sales_agent import run_sales_agent
from app.agents.state import PipelineState
from app.config import Settings
from app.llm.base import LLMProvider


def _node(agent, *dependencies):
    """Wrap an async agent so LangGraph awaits it. A plain lambda would hand back a coroutine."""

    async def run(state: PipelineState):
        return await agent(state, *dependencies)

    return run


def route_after_sales(state: PipelineState) -> str:
    return "reporting_agent" if state.get("disqualified") else "crm_agent"


def build_graph(
    llm: LLMProvider,
    research_source: ResearchSource,
    crm_adapter: CrmAdapter,
    notifier: NotifyAdapter,
    settings: Settings,
):
    graph = StateGraph(PipelineState)

    graph.add_node("research_agent", _node(run_research_agent, llm, research_source))
    graph.add_node("sales_agent", _node(run_sales_agent, llm))
    graph.add_node("crm_agent", _node(run_crm_agent, crm_adapter))
    graph.add_node("communication_agent", _node(run_communication_agent, llm))
    graph.add_node("send_outreach", _node(send_outreach, notifier))
    graph.add_node("reporting_agent", run_reporting_agent)

    graph.set_entry_point("research_agent")
    graph.add_edge("research_agent", "sales_agent")
    graph.add_conditional_edges(
        "sales_agent",
        route_after_sales,
        {"crm_agent": "crm_agent", "reporting_agent": "reporting_agent"},
    )
    graph.add_edge("crm_agent", "communication_agent")
    graph.add_edge("communication_agent", "send_outreach")
    graph.add_edge("send_outreach", "reporting_agent")
    graph.add_edge("reporting_agent", END)

    interrupt_before = []
    if settings.require_approval_for_crm_write:
        interrupt_before.append("crm_agent")
    if settings.require_approval_for_outreach:
        # Outreach is drafted by communication_agent but only *sent* via the
        # separate send_outreach node, which is where we actually gate.
        interrupt_before.append("send_outreach")

    checkpointer = MemorySaver()
    return graph.compile(checkpointer=checkpointer, interrupt_before=interrupt_before or None)
