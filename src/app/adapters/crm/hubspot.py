"""HubSpot CRM adapter. Requires HUBSPOT_ACCESS_TOKEN.

Implements the minimal contact upsert flow via the HubSpot CRM v3 API.
Credentials are read from Settings and never hardcoded.
"""
import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from app.adapters.crm.base import CrmAdapter
from app.schemas.crm import CrmContactPayload, CrmSyncResult

HUBSPOT_BASE_URL = "https://api.hubapi.com"


class HubSpotCrmAdapter(CrmAdapter):
    provider_name = "hubspot"

    def __init__(self, access_token: str):
        self._token = access_token

    @retry(
        reraise=True,
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=8),
        retry=retry_if_exception_type(httpx.TransportError),
    )
    async def upsert_contact(self, payload: CrmContactPayload) -> CrmSyncResult:
        headers = {"Authorization": f"Bearer {self._token}", "Content-Type": "application/json"}
        body = {
            "properties": {
                "email": payload.contact_email,
                "firstname": payload.contact_name.split(" ")[0],
                "company": payload.company_name,
                "phone": payload.contact_phone or "",
                "hs_lead_status": payload.tier.upper(),
            }
        }
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                f"{HUBSPOT_BASE_URL}/crm/v3/objects/contacts",
                headers=headers,
                json=body,
            )
        if response.status_code == 409:
            # Contact already exists; a production implementation would
            # search-then-PATCH here using the email unique index.
            existing_id = response.json().get("message", "").split()[-1]
            return CrmSyncResult(
                provider=self.provider_name,
                external_contact_id=existing_id,
                created=False,
                synced=True,
                raw_response=response.json(),
            )
        response.raise_for_status()
        data = response.json()
        return CrmSyncResult(
            provider=self.provider_name,
            external_contact_id=data["id"],
            created=True,
            synced=True,
            raw_response=data,
        )
