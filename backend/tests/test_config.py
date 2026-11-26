from __future__ import annotations

import importlib

import pytest

from app.core import config


def test_missing_jwt_secret_key_raises_error(monkeypatch):
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    try:
        with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
            importlib.reload(config)
    finally:
        monkeypatch.undo()
        importlib.reload(config)


@pytest.mark.parametrize("blank_value", ["", "   "])
def test_blank_jwt_secret_key_raises_error(monkeypatch, blank_value):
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
