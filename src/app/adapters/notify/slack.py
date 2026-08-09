"""Slack notification adapter using a bot token."""
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.adapters.notify.base import NotifyAdapter
from app.schemas.communication import OutreachDraft


class SlackNotifyAdapter(NotifyAdapter):
    def __init__(self, bot_token: str, default_channel: str):
        self._token = bot_token
        self._channel = default_channel

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=6))
    async def send(self, draft: OutreachDraft, to: str) -> dict:
        headers = {"Authorization": f"Bearer {self._token}", "Content-Type": "application/json"}
        body = {"channel": to or self._channel, "text": f"*{draft.subject or 'New Lead Update'}*\n{draft.body}"}
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post("https://slack.com/api/chat.postMessage", headers=headers, json=body)
        response.raise_for_status()
        return response.json()
