"""Endpoints for starting and inspecting pipeline runs."""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import verify_api_key
from app.config import Settings, get_settings
from app.db.session import get_session
from app.rate_limit import limiter
from app.schemas.lead import LeadIntake
from app.services.pipeline_service import PipelineService
from app.webhooks import verify_webhook_signature

router = APIRouter(prefix="/api/v1/runs", tags=["runs"], dependencies=[Depends(verify_api_key)])


@router.post("", status_code=201)
@limiter.limit(get_settings().rate_limit_per_minute)
async def start_run(
    request: Request,
    lead: LeadIntake,
    idempotency_key: str | None = None,
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
):
    service = PipelineService(session=session, settings=settings)
    run = await service.start_run(lead, idempotency_key=idempotency_key)
    return {"run_id": run.id, "status": run.status.value}


@router.get("/{run_id}")
async def get_run(run_id: str, session: AsyncSession = Depends(get_session)):
    from app.db.models import LeadRun

    run = await session.get(LeadRun, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return {
        "run_id": run.id,
        "status": run.status.value,
        "company_name": run.company_name,
        "state": run.state,
        "error": run.error,
    }


n8n_router = APIRouter(prefix="/api/v1/webhooks", tags=["webhooks"])


@n8n_router.post("/n8n/lead-intake", status_code=201)
async def n8n_lead_intake(
    request: Request,
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
):
    """Signed webhook entrypoint used by the n8n lead-intake workflow.
    Verifies HMAC-SHA256 signature before touching the pipeline."""
    import json

    body = await verify_webhook_signature(request)
    payload = json.loads(body)
    lead = LeadIntake.model_validate(payload)

    service = PipelineService(session=session, settings=settings)
    run = await service.start_run(lead, idempotency_key=payload.get("idempotency_key"))
    return {"run_id": run.id, "status": run.status.value}
