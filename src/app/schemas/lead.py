"""Input contract: the lead/opportunity that enters the pipeline."""
from pydantic import BaseModel, EmailStr, Field


class LeadIntake(BaseModel):
    company_name: str = Field(..., min_length=1, max_length=255)
    contact_name: str = Field(..., min_length=1, max_length=255)
    contact_email: EmailStr
    contact_phone: str | None = None
    website: str | None = None
    industry: str | None = None
    notes: str | None = Field(default=None, max_length=2000)
    source: str = Field(default="manual", description="e.g. website_form, n8n, api")
