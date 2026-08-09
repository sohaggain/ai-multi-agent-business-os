"""HMAC-SHA256 webhook signature verification for inbound n8n triggers."""
import hashlib
import hmac

from fastapi import HTTPException, Request, status

from app.config import get_settings


async def verify_webhook_signature(request: Request) -> bytes:
    settings = get_settings()
    body = await request.body()
    signature = request.headers.get("X-Signature-256", "")
    expected = hmac.new(
        settings.n8n_webhook_secret.encode(), body, hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(signature, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid webhook signature",
        )
    return body
