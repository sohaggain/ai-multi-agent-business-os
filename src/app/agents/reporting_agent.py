"""Reporting Agent: compiles the full run into an executive-summary report."""
from app.agents.state import PipelineState
from app.schemas.report import PipelineReport


async def run_reporting_agent(state: PipelineState) -> PipelineState:
    lead = state["lead"]
    sales = state.get("sales") or {}
    research = state.get("research") or {}
    crm = state.get("crm")
    communication = state.get("communication")

    if state.get("disqualified"):
        summary = (
            f"{lead['company_name']} was disqualified: "
            f"{sales.get('disqualification_reason', 'did not meet qualification criteria')}."
        )
        next_action = "No further action. Archive lead."
    else:
        summary = (
            f"{lead['company_name']} scored {sales.get('score', 0)}/100 "
            f"({sales.get('tier', 'unknown')} tier). "
            f"{research.get('company_summary', '')}"
        )
        next_action = (
            "Awaiting outreach approval" if not communication else "Follow up after outreach is sent"
        )

    report = PipelineReport(
        run_id=state["run_id"],
        company_name=lead["company_name"],
        lead_score=sales.get("score", 0),
        tier=sales.get("tier", "unscored"),
        summary=summary,
        recommended_next_action=next_action,
        crm_synced=bool(crm and crm.get("synced")),
        outreach_drafted=bool(communication),
        key_signals=[s["label"] for s in research.get("signals", [])],
    )
    state["report"] = report.model_dump(mode="json")
    return state
