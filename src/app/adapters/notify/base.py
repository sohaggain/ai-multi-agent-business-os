"""Common interface for outbound notification/communication channels."""
from abc import ABC, abstractmethod

from app.schemas.communication import OutreachDraft


class NotifyAdapter(ABC):
    @abstractmethod
    async def send(self, draft: OutreachDraft, to: str) -> dict:
        raise NotImplementedError
