"""Playwright E2E：依赖已启动的前端 (5173) 与后端 (8000)。"""

import os

import pytest

FRONTEND_URL = os.getenv("E2E_BASE_URL", "http://localhost:5173")
API_URL = os.getenv("E2E_API_URL", "http://localhost:8000")


@pytest.fixture(scope="session")
def browser_context_args():
    return {"locale": "zh-CN", "viewport": {"width": 1280, "height": 720}}


@pytest.fixture(scope="session")
def base_url():
    return FRONTEND_URL


def pytest_configure(config):
    config.addinivalue_line("markers", "e2e: 浏览器端到端测试")


@pytest.fixture(scope="session", autouse=True)
def _check_servers():
    """会话开始时探测服务是否可用，避免整批用例莫名失败。"""
    import urllib.error
    import urllib.request

    for name, url in [("前端", FRONTEND_URL), ("后端", f"{API_URL}/health")]:
        try:
            urllib.request.urlopen(url, timeout=3)
        except (urllib.error.URLError, TimeoutError) as e:
            pytest.skip(f"{name}未启动 ({url}): {e}")
