import json
import uuid

import requests

from tests.ui_selenium.config import API_URL, DEMO_PASS, DEMO_USER


def login_via_api(username: str = DEMO_USER, password: str = DEMO_PASS) -> dict:
    resp = requests.post(
        f"{API_URL}/api/v1/auth/login",
        json={"username": username, "password": password},
        timeout=10,
    )
    data = resp.json()
    assert data["code"] == 0, data
    return data["data"]


def inject_session(driver, base_url: str, token: str, user: dict):
    driver.get(base_url)
    driver.execute_script(
        "localStorage.setItem('token', arguments[0]);"
        "localStorage.setItem('user', arguments[1]);",
        token,
        json.dumps(user, ensure_ascii=False),
    )
    driver.refresh()


def login_via_api_and_inject(driver, base_url: str, username: str = DEMO_USER, password: str = DEMO_PASS):
    data = login_via_api(username, password)
    inject_session(driver, base_url, data["access_token"], data["user"])


def register_via_api() -> dict:
    username = f"sel_{uuid.uuid4().hex[:10]}"
    resp = requests.post(
        f"{API_URL}/api/v1/auth/register",
        json={"username": username, "password": "Test123456", "phone": "13900000000"},
        timeout=10,
    )
    data = resp.json()
    assert data["code"] == 0, data
    return {"username": username, **data["data"]}
