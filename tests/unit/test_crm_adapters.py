"""Unit tests: HubSpot adapter using respx-mocked HTTP (no real network)."""
import httpx
import pytest
import respx

from app.adapters.crm.hubspot import HubSpotCrmAdapter
from app.schemas.crm import CrmContactPayload


@pytest.mark.asyncio
@respx.mock
async def test_hubspot_upsert_creates_new_contact():
    respx.post("https://api.hubapi.com/crm/v3/objects/contacts").mock(
        return_value=httpx.Response(201, json={"id": "12345"})
    )
    adapter = HubSpotCrmAdapter(access_token="fake-token")
    payload = CrmContactPayload(
        company_name="Acme",
        contact_name="Jordan Rivera",
        contact_email="jordan@acme.com",
        lead_score=90,
        tier="hot",
    )
    result = await adapter.upsert_contact(payload)
    assert result.external_contact_id == "12345"
    assert result.created is True


@pytest.mark.asyncio
@respx.mock
async def test_hubspot_upsert_handles_duplicate_contact():
    respx.post("https://api.hubapi.com/crm/v3/objects/contacts").mock(
        return_value=httpx.Response(
            409, json={"message": "Contact already exists with ID 999"}
        )
    )
    adapter = HubSpotCrmAdapter(access_token="fake-token")
    payload = CrmContactPayload(
        company_name="Acme",
        contact_name="Jordan Rivera",
        contact_email="jordan@acme.com",
        lead_score=90,
        tier="hot",
    )
    result = await adapter.upsert_contact(payload)
    assert result.created is False
    assert result.external_contact_id == "999"
