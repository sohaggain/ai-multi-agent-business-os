"""Unit tests: HMAC-SHA256 webhook signature verification."""
import hashlib
import hmac

import pytest
from fastapi import HTTPException
from starlette.requests import Request

from app.config import get_settings
from app.webhooks import verify_webhook_signature


def _make_request(body: bytes, signature: str) -> Request:
    async def receive():
        return {"type": "http.request", "body": body, "more_body": False}

    scope = {
        "type": "http",
        "headers": [(b"x-signature-256", signature.encode())],
    }
    return Request(scope, receive)


@pytest.mark.asyncio
async def test_valid_signature_passes():
    secret = get_settings().n8n_webhook_secret
    body = b'{"company_name": "Acme"}'
    signature = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    request = _make_request(body, signature)
    result = await verify_webhook_signature(request)
    assert result == body


@pytest.mark.asyncio
async def test_invalid_signature_raises_401():
    body = b'{"company_name": "Acme"}'
    request = _make_request(body, "not-the-real-signature")
    with pytest.raises(HTTPException) as exc_info:
        await verify_webhook_signature(request)
    assert exc_info.value.status_code == 401
