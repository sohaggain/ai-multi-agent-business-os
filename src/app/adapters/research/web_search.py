"""Web-search-backed research source.

This adapter defines the integration contract for an external search API
(e.g. Anthropic/OpenAI web search tools, Bing, Serper, Tavily). It is left
pluggable so any provider can be wired in via SEARCH_API_KEY without
changing agent logic.
"""
import os

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.adapters.research.base import ResearchSource


class TavilyResearchSource(ResearchSource):
    """Example implementation against the Tavily search API. Requires TAVILY_API_KEY."""

    def __init__(self, api_key: str | None = None):
        self._api_key = api_key or os.getenv("TAVILY_API_KEY")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=6))
    async def gather(self, company_name: str, website: str | None) -> str:
        if not self._api_key:
            raise RuntimeError("TAVILY_API_KEY is required for TavilyResearchSource")
        query = f"{company_name} company overview news"
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                "https://api.tavily.com/search",
                json={"api_key": self._api_key, "query": query, "max_results": 5},
            )
        response.raise_for_status()
        results = response.json().get("results", [])
        return "\n\n".join(f"{r.get('title', '')}: {r.get('content', '')}" for r in results)


class StaticResearchSource(ResearchSource):
    """Fallback source used when no search API key is configured (tests, demos).
    Returns whatever notes were provided at intake time."""

    async def gather(self, company_name: str, website: str | None) -> str:
        return (
            f"No external search API configured. Working from intake notes only for "
            f"{company_name} ({website or 'no website provided'})."
        )
