"""In-memory fake CRM adapter. Default provider for local dev, tests, and demos
where no real CRM credentials are configured."""
import uuid

from app.adapters.crm.base import CrmAdapter
from app.schemas.crm import CrmContactPayload, CrmSyncResult


class FakeCrmAdapter(CrmAdapter):
    provider_name = "fake"

    def __init__(self):
        self._contacts: dict[str, dict] = {}

    async def upsert_contact(self, payload: CrmContactPayload) -> CrmSyncResult:
        existing_id = next(
            (cid for cid, c in self._contacts.items() if c["contact_email"] == payload.contact_email),
            None,
        )
        contact_id = existing_id or str(uuid.uuid4())
        self._contacts[contact_id] = payload.model_dump(mode="json")
        return CrmSyncResult(
            provider=self.provider_name,
            external_contact_id=contact_id,
            created=existing_id is None,
            synced=True,
            raw_response=self._contacts[contact_id],
        )
