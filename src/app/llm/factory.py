"""Provider selection via a single environment variable (LLM_PROVIDER)."""
from app.config import Settings, get_settings
from app.llm.base import LLMProvider


def get_llm_provider(settings: Settings | None = None) -> LLMProvider:
    settings = settings or get_settings()

    if settings.llm_provider == "anthropic":
        from app.llm.anthropic_provider import AnthropicProvider

        if not settings.anthropic_api_key:
            raise RuntimeError("ANTHROPIC_API_KEY is required when LLM_PROVIDER=anthropic")
        return AnthropicProvider(api_key=settings.anthropic_api_key, model=settings.anthropic_model)

    if settings.llm_provider == "openai":
        from app.llm.openai_provider import OpenAIProvider

        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is required when LLM_PROVIDER=openai")
        return OpenAIProvider(api_key=settings.openai_api_key, model=settings.openai_model)

    raise ValueError(f"Unsupported LLM_PROVIDER: {settings.llm_provider}")
