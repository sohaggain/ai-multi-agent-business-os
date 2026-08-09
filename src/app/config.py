"""Application configuration loaded from environment variables."""
from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    app_name: str = "AI Multi-Agent Business Operating System"
    environment: Literal["development", "staging", "production"] = "development"
    api_key: str = Field(default="dev-local-key", description="Static API key for inbound requests")
    log_level: str = "INFO"

    # LLM provider
    llm_provider: Literal["anthropic", "openai"] = "anthropic"
    anthropic_api_key: str | None = None
    anthropic_model: str = "claude-sonnet-4-6"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1"

    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/business_os"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # CRM adapter selection
    crm_provider: Literal["hubspot", "gohighlevel", "fake"] = "fake"
    hubspot_access_token: str | None = None
    gohighlevel_api_key: str | None = None

    # Notifications
    slack_bot_token: str | None = None
    slack_default_channel: str = "#sales"
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None

    # Webhook / n8n
    n8n_webhook_secret: str = "change-me"

    # Human-in-the-loop
    require_approval_for_crm_write: bool = True
    require_approval_for_outreach: bool = True

    # Rate limiting
    rate_limit_per_minute: str = "60/minute"


@lru_cache
def get_settings() -> Settings:
    return Settings()
