"""FastAPI application entrypoint for the AI Multi-Agent Business Operating System."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.config import get_settings
from app.db.base import Base
from app.db.session import engine
from app.logging_config import configure_logging, get_logger
from app.rate_limit import limiter
from app.routers.approvals import router as approvals_router
from app.routers.health import router as health_router
from app.routers.runs import n8n_router, router as runs_router

settings = get_settings()
configure_logging(settings.log_level)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        # In production, use Alembic migrations instead of create_all.
        await conn.run_sync(Base.metadata.create_all)
    logger.info("startup_complete", environment=settings.environment)
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    description=(
        "Five-agent LangGraph pipeline (Research -> Sales -> CRM -> Communication -> "
        "Reporting) exposed over REST, webhooks, and MCP."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

app.include_router(health_router)
app.include_router(runs_router)
app.include_router(n8n_router)
app.include_router(approvals_router)
