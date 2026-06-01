"""全局 pytest 配置与共享 fixture。"""

import sys
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

root_path = Path(__file__).resolve().parents[1]
tests_path = Path(__file__).resolve().parent
backend_path = root_path / "backend"
sys.path.insert(0, str(root_path))
sys.path.insert(0, str(tests_path))
sys.path.insert(0, str(backend_path))

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def auth_headers(client):
    """demo 账号登录头。"""
    resp = client.post("/api/v1/auth/login", json={"username": "demo", "password": "123456"})
    assert resp.json()["code"] == 0, resp.json()
    token = resp.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def new_user(client):
    """每次测试创建独立用户，避免注册冲突。"""
    username = f"test_{uuid.uuid4().hex[:10]}"
    resp = client.post(
        "/api/v1/auth/register",
        json={"username": username, "password": "Test123456", "phone": "13900000000"},
    )
    assert resp.json()["code"] == 0, resp.json()
    token = resp.json()["data"]["access_token"]
    return {
        "username": username,
        "headers": {"Authorization": f"Bearer {token}"},
    }
