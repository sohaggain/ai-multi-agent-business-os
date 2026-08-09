"""SMTP email adapter for outreach delivery."""
import smtplib
from email.mime.text import MIMEText

from app.adapters.notify.base import NotifyAdapter
from app.schemas.communication import OutreachDraft


class SmtpNotifyAdapter(NotifyAdapter):
    def __init__(self, host: str, port: int, user: str, password: str):
        self._host = host
        self._port = port
        self._user = user
        self._password = password

    async def send(self, draft: OutreachDraft, to: str) -> dict:
        message = MIMEText(draft.body)
        message["Subject"] = draft.subject or "Following up"
        message["From"] = self._user
        message["To"] = to

        with smtplib.SMTP(self._host, self._port) as server:
            server.starttls()
            server.login(self._user, self._password)
            server.sendmail(self._user, [to], message.as_string())

        return {"status": "sent", "to": to}
