"""Structured output contract for the Communication Agent."""
from pydantic import BaseModel, Field


class OutreachDraft(BaseModel):
    channel: str = Field(..., description="email | slack | whatsapp")
    subject: str | None = None
    body: str
    tone: str = Field(default="professional")
    call_to_action: str
    requires_human_approval: bool = True
