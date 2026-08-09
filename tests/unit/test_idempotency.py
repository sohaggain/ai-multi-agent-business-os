"""Unit tests: Redis-backed idempotency using fakeredis (no real Redis needed)."""
import fakeredis.aioredis
import pytest

import app.idempotency as idempotency_module


@pytest.fixture(autouse=True)
def patch_redis(monkeypatch):
    fake_client = fakeredis.aioredis.FakeRedis(decode_responses=True)
    monkeypatch.setattr(idempotency_module, "_client", fake_client)
    monkeypatch.setattr(idempotency_module, "get_redis", lambda: fake_client)
    yield


@pytest.mark.asyncio
async def test_first_claim_succeeds():
    claimed = await idempotency_module.claim_idempotency_key("lead:abc")
    assert claimed is True


@pytest.mark.asyncio
async def test_second_claim_of_same_key_fails():
    await idempotency_module.claim_idempotency_key("lead:abc")
    claimed_again = await idempotency_module.claim_idempotency_key("lead:abc")
    assert claimed_again is False


@pytest.mark.asyncio
async def test_different_keys_both_succeed():
    first = await idempotency_module.claim_idempotency_key("lead:a")
    second = await idempotency_module.claim_idempotency_key("lead:b")
    assert first is True
    assert second is True
