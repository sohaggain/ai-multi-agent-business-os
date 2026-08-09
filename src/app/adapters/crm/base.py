"""Common interface for swappable CRM providers."""
from abc import ABC, abstractmethod

from app.schemas.crm import CrmContactPayload, CrmSyncResult


class CrmAdapter(ABC):
    provider_name: str

    @abstractmethod
    async def upsert_contact(self, payload: CrmContactPayload) -> CrmSyncResult:
        raise NotImplementedError
