"""用户认证：登录、注册、当前用户。"""

import pytest

from tests.helpers.assertions import assert_ok

pytestmark = pytest.mark.api


def test_login_success(client):
    data = assert_ok(
        client.post("/api/v1/auth/login", json={"username": "demo", "password": "123456"}),
    )
    assert "access_token" in data
    assert data["user"]["username"] == "demo"


def test_login_failed(client):
    body = client.post("/api/v1/auth/login", json={"username": "demo", "password": "wrong"}).json()
    assert body["code"] == 401


def test_register_and_me(client, new_user):
    data = assert_ok(client.get("/api/v1/auth/me", headers=new_user["headers"]))
    assert data["username"] == new_user["username"]


def test_register_duplicate_username(client, new_user):
    username = new_user["username"]
    body = client.post(
        "/api/v1/auth/register",
        json={"username": username, "password": "Test123456"},
    ).json()
    assert body["code"] == 400
