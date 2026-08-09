"""Selects the configured CRM adapter at runtime."""
from app.adapters.crm.base import CrmAdapter
from app.config import Settings, get_settings


def get_crm_adapter(settings: Settings | None = None) -> CrmAdapter:
    settings = settings or get_settings()

    if settings.crm_provider == "hubspot":
        from app.adapters.crm.hubspot import HubSpotCrmAdapter

        if not settings.hubspot_access_token:
            raise RuntimeError("HUBSPOT_ACCESS_TOKEN is required when CRM_PROVIDER=hubspot")
        return HubSpotCrmAdapter(access_token=settings.hubspot_access_token)

    if settings.crm_provider == "gohighlevel":
        from app.adapters.crm.gohighlevel import GoHighLevelCrmAdapter

        if not settings.gohighlevel_api_key:
            raise RuntimeError("GOHIGHLEVEL_API_KEY is required when CRM_PROVIDER=gohighlevel")
        return GoHighLevelCrmAdapter(api_key=settings.gohighlevel_api_key)

    from app.adapters.crm.fake import FakeCrmAdapter

    return FakeCrmAdapter()
