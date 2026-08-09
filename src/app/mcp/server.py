"""MCP server exposing the business-OS pipeline as Model Context Protocol
tools, so any MCP-compatible client (Claude Desktop, an external agent
orchestrator, etc.) can drive the same pipeline this FastAPI service exposes
over REST.

Transport: Streamable HTTP (recommended over stdio for a service that also
needs to run as a normal web process).

Tools exposed:
  - start_lead_pipeline(company_name, contact_name, contact_email, ...)
  - get_run_status(run_id)
  - approve_crm_write(run_id)
  - approve_outreach(run_id)
  - get_report(run_id)
  - list_recent_runs(limit)
"""
from mcp.server.fastmcp import FastMCP

from app.config import get_settings
from app.db.models import LeadRun, Report
from app.db.session import AsyncSessionLocal
from app.schemas.lead import LeadIntake
from app.services.pipeline_service import PipelineService

mcp = FastMCP("ai-multi-agent-business-os")


@mcp.tool()
async def start_lead_pipeline(
    company_name: str,
    contact_name: str,
    contact_email: str,
    website: str | None = None,
    industry: str | None = None,
    notes: str | None = None,
    idempotency_key: str | None = None,
) -> dict:
    """Kick off the 5-agent pipeline (research -> sales -> crm -> communication -> report) for a lead."""
    lead = LeadIntake(
        company_name=company_name,
        contact_name=contact_name,
        contact_email=contact_email,
        website=website,
        industry=industry,
        notes=notes,
        source="mcp",
    )
    async with AsyncSessionLocal() as session:
        service = PipelineService(session=session, settings=get_settings())
        run = await service.start_run(lead, idempotency_key=idempotency_key)
        return {"run_id": run.id, "status": run.status.value}


@mcp.tool()
async def get_run_status(run_id: str) -> dict:
    """Get the current status and state snapshot for a pipeline run."""
    async with AsyncSessionLocal() as session:
        run = await session.get(LeadRun, run_id)
        if not run:
            return {"error": "run not found"}
        return {"run_id": run.id, "status": run.status.value, "state": run.state}


@mcp.tool()
async def approve_crm_write(run_id: str) -> dict:
    """Human-in-the-loop approval to allow the CRM Agent to write the contact."""
    async with AsyncSessionLocal() as session:
        service = PipelineService(session=session, settings=get_settings())
        run = await service.approve_crm(run_id)
        return {"run_id": run.id, "status": run.status.value}


@mcp.tool()
async def approve_outreach(run_id: str) -> dict:
    """Human-in-the-loop approval to allow the Communication Agent to send the drafted outreach."""
    async with AsyncSessionLocal() as session:
        service = PipelineService(session=session, settings=get_settings())
        run = await service.approve_outreach(run_id)
        return {"run_id": run.id, "status": run.status.value}


@mcp.tool()
async def get_report(run_id: str) -> dict:
    """Fetch the final Reporting Agent output for a completed run."""
    async with AsyncSessionLocal() as session:
        run = await session.get(LeadRun, run_id)
        if not run or not run.report:
            return {"error": "report not available yet"}
        report: Report = run.report
        return {
            "run_id": run_id,
            "summary": report.summary,
            "lead_score": report.lead_score,
            "recommended_next_action": report.recommended_next_action,
        }


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
