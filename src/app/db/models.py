"""SQLAlchemy ORM models for the multi-agent business pipeline."""
import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class RunStatus(str, Enum):
    PENDING = "pending"
    RESEARCHING = "researching"
    QUALIFYING = "qualifying"
    AWAITING_CRM_APPROVAL = "awaiting_crm_approval"
    SYNCING_CRM = "syncing_crm"
    AWAITING_OUTREACH_APPROVAL = "awaiting_outreach_approval"
    COMMUNICATING = "communicating"
    REPORTING = "reporting"
    COMPLETED = "completed"
    FAILED = "failed"
    DISQUALIFIED = "disqualified"


class LeadRun(Base):
    """One execution of the 5-agent pipeline for a single lead/opportunity."""

    __tablename__ = "lead_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    idempotency_key: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    company_name: Mapped[str] = mapped_column(String(255))
    contact_name: Mapped[str] = mapped_column(String(255))
    contact_email: Mapped[str] = mapped_column(String(255))
    source: Mapped[str] = mapped_column(String(100), default="manual")
    status: Mapped[RunStatus] = mapped_column(SAEnum(RunStatus), default=RunStatus.PENDING)
    state: Mapped[dict] = mapped_column(JSON, default=dict)  # full LangGraph state snapshot
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    steps: Mapped[list["AgentStep"]] = relationship(back_populates="run", cascade="all, delete-orphan")
    report: Mapped["Report"] = relationship(back_populates="run", uselist=False, cascade="all, delete-orphan")


class AgentStep(Base):
    """Audit trail entry for a single agent's execution within a run."""

    __tablename__ = "agent_steps"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    run_id: Mapped[str] = mapped_column(ForeignKey("lead_runs.id"))
    agent_name: Mapped[str] = mapped_column(String(100))
    input_snapshot: Mapped[dict] = mapped_column(JSON, default=dict)
    output_snapshot: Mapped[dict] = mapped_column(JSON, default=dict)
    tokens_used: Mapped[int | None] = mapped_column(nullable=True)
    latency_ms: Mapped[int | None] = mapped_column(nullable=True)
    succeeded: Mapped[bool] = mapped_column(default=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    run: Mapped["LeadRun"] = relationship(back_populates="steps")


class Report(Base):
    """Final reporting-agent output for a completed run."""

    __tablename__ = "reports"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    run_id: Mapped[str] = mapped_column(ForeignKey("lead_runs.id"), unique=True)
    summary: Mapped[str] = mapped_column(Text)
    lead_score: Mapped[int] = mapped_column(default=0)
    recommended_next_action: Mapped[str] = mapped_column(String(255))
    full_payload: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    run: Mapped["LeadRun"] = relationship(back_populates="report")
