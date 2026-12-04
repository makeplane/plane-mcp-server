"""Encryption at rest for the OAuth token store (TOKEN_STORE_ENCRYPTION_KEY)."""

from __future__ import annotations

import asyncio

import pytest
from cryptography.fernet import Fernet
from key_value.aio.stores.memory import MemoryStore
from key_value.aio.wrappers.encryption import FernetEncryptionWrapper

from plane_mcp import storage

_STORAGE_ENV_VARS = (
    "REDIS_URL",
    "REDIS_HOST",
    "REDIS_PORT",
    "REDIS_PASSWORD",
    "REDIS_SSL",
    "ELASTICACHE_SECRET_ARN",
    "REDIS_AUTH_TOKEN_KEY",
    "TOKEN_STORE_ENCRYPTION_KEY",
)


@pytest.fixture(autouse=True)
def _isolated_env(monkeypatch):
    """Clear storage-related env vars and skip the startup PING."""
    for key in _STORAGE_ENV_VARS:
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setattr(storage, "_ping_redis", lambda *a, **kw: None)
    monkeypatch.setattr(storage, "_ping_redis_url", lambda *a, **kw: None)


def _configure_redis(monkeypatch) -> None:
    monkeypatch.setenv("REDIS_HOST", "localhost")
    monkeypatch.setenv("REDIS_PORT", "6379")


def test_without_key_store_is_not_wrapped(monkeypatch):
    _configure_redis(monkeypatch)

    store = storage.build_token_store()

    assert not isinstance(store, FernetEncryptionWrapper)


def test_with_key_store_is_wrapped(monkeypatch):
    _configure_redis(monkeypatch)
    monkeypatch.setenv("TOKEN_STORE_ENCRYPTION_KEY", Fernet.generate_key().decode())

    store = storage.build_token_store()

    assert isinstance(store, FernetEncryptionWrapper)


def test_invalid_key_fails_fast(monkeypatch):
    _configure_redis(monkeypatch)
    monkeypatch.setenv("TOKEN_STORE_ENCRYPTION_KEY", "not-a-fernet-key")

    with pytest.raises(RuntimeError, match="TOKEN_STORE_ENCRYPTION_KEY"):
        storage.build_token_store()


def test_values_are_encrypted_and_plaintext_stays_readable():
    key = Fernet.generate_key()
    inner = MemoryStore()
    collection = "mcp-upstream-tokens"

    async def scenario() -> None:
        # A record written before encryption was enabled must stay readable.
        await inner.put("legacy", {"access_token": "legacy-secret"}, collection=collection)

        wrapped = FernetEncryptionWrapper(
            key_value=inner,
            fernet=Fernet(key),
            raise_on_decryption_error=False,
        )
        assert await wrapped.get("legacy", collection=collection) == {"access_token": "legacy-secret"}

        await wrapped.put("new", {"access_token": "new-secret"}, collection=collection)
        stored = await inner.get("new", collection=collection)

        assert stored is not None
        assert stored != {"access_token": "new-secret"}
        assert "new-secret" not in str(stored)
        assert await wrapped.get("new", collection=collection) == {"access_token": "new-secret"}

    asyncio.run(scenario())
