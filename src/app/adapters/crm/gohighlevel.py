"""GoHighLevel CRM adapter. Requires GOHIGHLEVEL_API_KEY."""
import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from app.adapters.crm.base import CrmAdapter
from app.schemas.crm import CrmContactPayload, CrmSyncResult

GHL_BASE_URL = "https://services.leadconnectorhq.com"


class GoHighLevelCrmAdapter(CrmAdapter):
    provider_name = "gohighlevel"

    def __init__(self, api_key: str, location_id: str = ""):
        self._api_key = api_key
        self._location_id = location_id

    @retry(
        reraise=True,
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=8),
        retry=retry_if_exception_type(httpx.TransportError),
    )
    async def upsert_contact(self, payload: CrmContactPayload) -> CrmSyncResult:
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Version": "2021-07-28",
            "Content-Type": "application/json",
        }
        body = {
            "locationId": self._location_id,
            "name": payload.contact_name,
            "email": payload.contact_email,
            "phone": payload.contact_phone,
            "companyName": payload.company_name,
            "tags": payload.tags,
        }
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(f"{GHL_BASE_URL}/contacts/upsert", headers=headers, json=body)
        response.raise_for_status()
        data = response.json()
        contact = data.get("contact", data)
        return CrmSyncResult(
            provider=self.provider_name,
            external_contact_id=contact.get("id", "unknown"),
            created=data.get("new", True),
            synced=True,
            raw_response=data,
        )
