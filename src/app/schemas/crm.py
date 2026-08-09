"""Structured output / interchange contract for the CRM Agent."""
from pydantic import BaseModel, EmailStr


class CrmContactPayload(BaseModel):
    company_name: str
    contact_name: str
    contact_email: EmailStr
    contact_phone: str | None = None
    lead_score: int
    tier: str
    tags: list[str] = []
    notes: str | None = None


class CrmSyncResult(BaseModel):
    provider: str
    external_contact_id: str
    created: bool
    synced: bool
    raw_response: dict | None = None
