from __future__ import annotations

import importlib

import pytest

from app.core import config
from tests.conftest import assert_disposable_test_database


def test_missing_jwt_secret_key_raises_error(monkeypatch):
    monkeypatch.setenv("CI", "1")
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    try:
        with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
            importlib.reload(config)
    finally:
        monkeypatch.undo()
        importlib.reload(config)


@pytest.mark.parametrize("blank_value", ["", "   "])
def test_blank_jwt_secret_key_raises_error(monkeypatch, blank_value):
    monkeypatch.setenv("CI", "1")
    monkeypatch.setenv("JWT_SECRET_KEY", blank_value)
    try:
        with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
            importlib.reload(config)
    finally:
        monkeypatch.undo()
        importlib.reload(config)


def test_jwt_secret_key_loaded_from_environment(monkeypatch):
    custom_secret = "custom-environment-jwt-secret-key-32-bytes"
    monkeypatch.setenv("JWT_SECRET_KEY", custom_secret)
    try:
        reloaded = importlib.reload(config)
        assert reloaded.JWT_SECRET_KEY == custom_secret
    finally:
        monkeypatch.undo()
        importlib.reload(config)


def test_sqlite_fallback_is_not_configured():
    assert not hasattr(config, "DATABASE_URL")


def test_azure_defaults_cookie_secure_to_true(monkeypatch):
    monkeypatch.setenv("APP_ENV", "azure")
    monkeypatch.delenv("COOKIE_SECURE", raising=False)
    try:
        reloaded = importlib.reload(config)
        assert reloaded.COOKIE_SECURE is True
    finally:
        monkeypatch.undo()
        importlib.reload(config)


@pytest.mark.parametrize("unsafe_db", ["rachunki_dev", "rachunki-db", "app.db", "master", ""])
def test_disposable_database_guard_rejects_non_test_databases(unsafe_db):
    with pytest.raises(RuntimeError, match="non-disposable"):
        assert_disposable_test_database(unsafe_db)


def test_disposable_database_guard_accepts_ephemeral_test_database():
    assert_disposable_test_database("rachunki_test_" + "a" * 32)


def test_password_reset_response_schema_excludes_reset_token():
    from app.schemas.auth import PasswordResetResponse

    assert "reset_token" not in PasswordResetResponse.model_fields
    resp = PasswordResetResponse(message="Password reset instructions sent if email exists")
    assert resp.model_dump() == {"message": "Password reset instructions sent if email exists"}


@pytest.mark.parametrize("bad_username", ["alice@example.com", "alice smith", "bob\ttab"])
def test_signup_schema_rejects_at_sign_and_whitespace_in_username(bad_username):
    from pydantic import ValidationError

    from app.schemas.auth import SignUpRequest

    with pytest.raises(ValidationError):
        SignUpRequest(
            name="Test",
            username=bad_username,
            email="valid@example.com",
            password="password123",
        )


@pytest.mark.parametrize("bad_email", ["not-an-email", "two@@example.com", "no-domain@localhost"])
def test_signup_schema_rejects_invalid_email_format(bad_email):
    from pydantic import ValidationError

    from app.schemas.auth import SignUpRequest

    with pytest.raises(ValidationError):
        SignUpRequest(
            name="Test",
            username="valid_user",
            email=bad_email,
            password="password123",
        )


def test_app_startup_fails_closed_without_sql_server_settings(monkeypatch):
    from fastapi.testclient import TestClient

    from app.core.database import dispose_engine, set_session_factory
    from app.main import app

    monkeypatch.setenv("CI", "1")
    monkeypatch.delenv("DB_HOST", raising=False)
    monkeypatch.delenv("DB_NAME", raising=False)
    set_session_factory(None)
    dispose_engine()

    with pytest.raises(ValueError, match="DB_HOST and DB_NAME are required"), TestClient(app):
        pass


def test_password_reset_bit_filter_compiles_for_sql_server():
    from sqlalchemy import false, select
    from sqlalchemy.dialects import mssql

    from app.models.user import PasswordResetToken

    stmt = select(PasswordResetToken).where(
        PasswordResetToken.token == "sample-token",
        PasswordResetToken.used == false(),
    )
    compiled_sql = str(stmt.compile(dialect=mssql.dialect()))
    assert "password_reset_tokens.used = 0" in compiled_sql
    assert " IS 0" not in compiled_sql
