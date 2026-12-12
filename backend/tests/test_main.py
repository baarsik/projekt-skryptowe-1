from __future__ import annotations

import os

import pytest

pytestmark = pytest.mark.skipif(
    os.environ.get("DB_INTEGRATION_TESTS") != "1",
    reason="Start local SQL Server and set DB_INTEGRATION_TESTS=1",
)


def test_read_root_unauthenticated_returns_401(api_client):
    response = api_client.get("/")
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


def test_read_root_authenticated_returns_hello_world(api_client):
    unique_username = "root_test_user"
    signup_payload = {
        "name": "Root Test User",
        "username": unique_username,
        "email": f"{unique_username}@example.com",
        "password": "password123",
    }
    signup_res = api_client.post("/auth/signup", json=signup_payload)
    assert signup_res.status_code == 201

    response = api_client.get("/")
    assert response.status_code == 200
    assert response.json() == {"msg": "Hello World"}
