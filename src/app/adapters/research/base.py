"""Common interface for research/data-gathering sources."""
from abc import ABC, abstractmethod


class ResearchSource(ABC):
    @abstractmethod
    async def gather(self, company_name: str, website: str | None) -> str:
        """Return raw, unstructured research text for the Research Agent to summarize."""
        raise NotImplementedError
