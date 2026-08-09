"""Coordinates the LangGraph pipeline with persistence (PostgreSQL) and
idempotency (Redis). This is the single place FastAPI routes and the MCP
server both call into, so REST and MCP stay behind-the-scenes identical.
"""
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.adapters.crm.factory import get_crm_adapter
from app.adapters.notify.email_smtp import SmtpNotifyAdapter
from app.adapters.notify.slack import SlackNotifyAdapter
from app.adapters.research.web_search import StaticResearchSource, TavilyResearchSource
from app.agents.graph import build_graph
from app.agents.state import new_state
from app.config import Settings
from app.db.models import LeadRun, Report, RunStatus
from app.idempotency import claim_idempotency_key
from app.llm.factory import get_llm_provider
from app.logging_config import get_logger
from app.schemas.lead import LeadIntake

logger = get_logger(__name__)


class PipelineService:
    def __init__(self, session: AsyncSession, settings: Settings):
        self.session = session
        self.settings = settings

    def _build_graph(self):
        llm = get_llm_provider(self.settings)
        crm = get_crm_adapter(self.settings)

        research_source = (
            TavilyResearchSource() if self.settings.environment != "development" else StaticResearchSource()
        )

        if self.settings.slack_bot_token:
            notifier = SlackNotifyAdapter(self.settings.slack_bot_token, self.settings.slack_default_channel)
        elif self.settings.smtp_host:
            notifier = SmtpNotifyAdapter(
                self.settings.smtp_host,
                self.settings.smtp_port,
                self.settings.smtp_user or "",
                self.settings.smtp_password or "",
            )
        else:
            notifier = SlackNotifyAdapter(bot_token="", default_channel="#sales")  # no-op-ish for local dev

        return build_graph(llm, research_source, crm, notifier, self.settings)

    async def start_run(self, lead: LeadIntake, idempotency_key: str | None = None) -> LeadRun:
        key = idempotency_key or f"{lead.contact_email}:{lead.company_name}"
        run_id = str(uuid.uuid4())

        first_seen = await claim_idempotency_key(key)
        if not first_seen:
            existing = await self._get_by_idempotency_key(key)
            if existing:
                logger.info("duplicate_run_suppressed", idempotency_key=key, run_id=existing.id)
                return existing

        run = LeadRun(
            id=run_id,
            idempotency_key=key,
            company_name=lead.company_name,
            contact_name=lead.contact_name,
            contact_email=lead.contact_email,
            source=lead.source,
            status=RunStatus.RESEARCHING,
            state=new_state(lead, run_id),
        )
        self.session.add(run)
        await self.session.commit()

        graph = self._build_graph()
        config = {"configurable": {"thread_id": run_id}}
        try:
            result_state = await graph.ainvoke(new_state(lead, run_id), config=config)
        except Exception as exc:  # noqa: BLE001 - persisted for operator visibility
            logger.error("pipeline_failed", run_id=run_id, error=str(exc))
            run.status = RunStatus.FAILED
            run.error = str(exc)
            await self.session.commit()
            return run

        run.state = dict(result_state)
        run.status = self._infer_status(result_state)
        await self.session.commit()
        return run

    async def approve_crm(self, run_id: str) -> LeadRun:
        run = await self.session.get(LeadRun, run_id)
        if not run:
            raise ValueError("run not found")
        run.state["crm_approved"] = True
        run.status = RunStatus.SYNCING_CRM
        await self.session.commit()

        graph = self._build_graph()
        config = {"configurable": {"thread_id": run_id}}
        result_state = await graph.ainvoke(None, config=config)  # resumes past interrupt

        run.state = dict(result_state)
        run.status = self._infer_status(result_state)
        await self._persist_report_if_present(run)
        await self.session.commit()
        return run

    async def approve_outreach(self, run_id: str) -> LeadRun:
        run = await self.session.get(LeadRun, run_id)
        if not run:
            raise ValueError("run not found")
        run.state["outreach_approved"] = True
        run.status = RunStatus.COMMUNICATING
        await self.session.commit()

        graph = self._build_graph()
        config = {"configurable": {"thread_id": run_id}}
        result_state = await graph.ainvoke(None, config=config)

        run.state = dict(result_state)
        run.status = self._infer_status(result_state)
        await self._persist_report_if_present(run)
        await self.session.commit()
        return run

    async def _persist_report_if_present(self, run: LeadRun) -> None:
        report_data = run.state.get("report")
        if report_data and not run.report:
            self.session.add(
                Report(
                    run_id=run.id,
                    summary=report_data["summary"],
                    lead_score=report_data["lead_score"],
                    recommended_next_action=report_data["recommended_next_action"],
                    full_payload=report_data,
                )
            )

    @staticmethod
    def _infer_status(state: dict) -> RunStatus:
        if state.get("report"):
            return RunStatus.DISQUALIFIED if state.get("disqualified") else RunStatus.COMPLETED
        if state.get("communication"):
            return RunStatus.AWAITING_OUTREACH_APPROVAL
        if state.get("crm"):
            return RunStatus.COMMUNICATING
        if state.get("sales"):
            return RunStatus.AWAITING_CRM_APPROVAL
        return RunStatus.QUALIFYING

    async def _get_by_idempotency_key(self, key: str) -> LeadRun | None:
        from sqlalchemy import select

        result = await self.session.execute(select(LeadRun).where(LeadRun.idempotency_key == key))
        return result.scalar_one_or_none()
