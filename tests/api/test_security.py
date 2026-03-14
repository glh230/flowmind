"""Tests for security utilities: password hashing and JWT tokens."""
from datetime import timedelta

import pytest

from src.api.security import (
    create_access_token,
    decode_token,
    hash_password,
    verify_password,
)


def test_password_hash_and_verify():
    """Hashed password verifies correctly."""
    plain = "supersecret123"
    hashed = hash_password(plain)
    assert hashed != plain
    assert verify_password(plain, hashed)


def test_wrong_password_fails():
    """Wrong password does not verify."""
    hashed = hash_password("correct-password")
    assert not verify_password("wrong-password", hashed)


def test_create_and_decode_token():
    """JWT round-trip works correctly."""
    payload = {"sub": "user-uuid-1234"}
    token = create_access_token(payload, expires_delta=timedelta(hours=1))
    decoded = decode_token(token)
    assert decoded["sub"] == "user-uuid-1234"


def test_expired_token_raises():
    """Expired JWT raises JWTError."""
    from jose import JWTError
    token = create_access_token({"sub": "x"}, expires_delta=timedelta(seconds=-1))
    with pytest.raises(JWTError):
        decode_token(token)


def test_tampered_token_raises():
    """Tampered JWT raises JWTError."""
    from jose import JWTError
    token = create_access_token({"sub": "x"})
    tampered = token[:-5] + "XXXXX"
    with pytest.raises(JWTError):
        decode_token(tampered)
