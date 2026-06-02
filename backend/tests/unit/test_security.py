"""Tests for security module."""
import pytest
from uuid import uuid4
from jose import JWTError

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
)


class TestPasswordHashing:
    def test_hash_and_verify(self):
        plain = "my-secret-password"
        hashed = hash_password(plain)
        assert hashed != plain
        assert verify_password(plain, hashed)
        assert not verify_password("wrong-password", hashed)

    def test_hash_is_stable_with_different_salts(self):
        h1 = hash_password("test123")
        h2 = hash_password("test123")
        assert h1 != h2  # different salts


class TestJWT:
    def test_access_token_roundtrip(self):
        user_id = uuid4()
        token = create_access_token(user_id)
        payload = decode_token(token)
        assert payload["sub"] == str(user_id)
        assert payload["type"] == "access"

    def test_refresh_token_roundtrip(self):
        user_id = uuid4()
        token = create_refresh_token(user_id)
        payload = decode_token(token)
        assert payload["sub"] == str(user_id)
        assert payload["type"] == "refresh"

    def test_invalid_token_raises(self):
        with pytest.raises(JWTError):
            decode_token("not.a.valid.token")

    def test_wrong_token_type(self):
        user_id = uuid4()
        refresh = create_refresh_token(user_id)
        payload = decode_token(refresh)
        assert payload["type"] == "refresh"
        # Validate the type is correct (access vs refresh check done in endpoint)
        assert payload["type"] != "access"
