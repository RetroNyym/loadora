import os
import sys
from pathlib import Path
from datetime import timedelta

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ["SECRET_KEY"] = "test-only-" + "x" * 48

from fastapi.testclient import TestClient
from pydantic import ValidationError
import pytest
from jose import jwt

from app.schemas.auth import RegisterRequest
from app.auth import create_access_token, ALGORITHM


def test_public_registration_cannot_create_admin():
    with pytest.raises(ValidationError):
        RegisterRequest(
            email="admin@example.org",
            username="attacker",
            password="A-secure-password-123",
            role="admin",
        )


def test_public_registration_can_create_company():
    value = RegisterRequest(
        email="company@example.org",
        username="company1",
        password="A-secure-password-123",
        role="company",
    )
    assert value.role == "company"


def test_jwt_subject_is_a_string():
    token = create_access_token({"sub": 42}, timedelta(minutes=5))
    payload = jwt.decode(token, os.environ["SECRET_KEY"], algorithms=[ALGORITHM])
    assert payload["sub"] == "42"


def test_short_secret_is_rejected(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "short")
    with pytest.raises(RuntimeError):
        create_access_token({"sub": "1"})
