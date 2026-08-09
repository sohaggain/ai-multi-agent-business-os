"""Human-in-the-loop approval endpoints. A human operator (sales manager)
must call these before the CRM write or outreach send happens."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import verify_api_key
from app.config import Settings, get_settings
from app.db.session import get_session
from app.services.pipeline_service import PipelineService

router = APIRouter(prefix="/api/v1/runs", tags=["approvals"], dependencies=[Depends(verify_api_key)])


@router.post("/{run_id}/approve/crm")
async def approve_crm(
    run_id: str,
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
):
    service = PipelineService(session=session, settings=settings)
    try:
        run = await service.approve_crm(run_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"run_id": run.id, "status": run.status.value}


@router.post("/{run_id}/approve/outreach")
async def approve_outreach(
    run_id: str,
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_settings),
):
    service = PipelineService(session=session, settings=settings)
    try:
        run = await service.approve_outreach(run_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"run_id": run.id, "status": run.status.value}
