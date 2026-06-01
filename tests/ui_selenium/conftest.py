"""Selenium E2E fixtures (requires frontend :5173 and backend :8000)."""

import os
import urllib.error
import urllib.request

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from tests.ui_selenium.components.header import AppHeader
from tests.ui_selenium.components.toast import Toast
from tests.ui_selenium.config import (
    API_URL,
    EXPLICIT_WAIT,
    FRONTEND_URL,
    HEADLESS,
    SCREENSHOT_DIR,
    WINDOW_SIZE,
)
from tests.ui_selenium.pages.base_page import BasePage


def _servers_up() -> None:
    for url in [FRONTEND_URL, f"{API_URL}/health"]:
        urllib.request.urlopen(url, timeout=5)


@pytest.fixture(scope="session", autouse=True)
def check_servers():
    try:
        _servers_up()
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        pytest.skip(f"Services not running: {e}")


@pytest.fixture(scope="session")
def base_url():
    return FRONTEND_URL


@pytest.fixture
def driver(request):
    opts = Options()
    if HEADLESS:
        opts.add_argument("--headless=new")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument(f"--window-size={WINDOW_SIZE[0]},{WINDOW_SIZE[1]}")
    opts.add_argument("--lang=zh-CN")

    service = Service(ChromeDriverManager().install())
    d = webdriver.Chrome(service=service, options=opts)
    d.implicitly_wait(0)
    d.set_page_load_timeout(30)

    yield d

    if getattr(request.node, "rep_call", None) and request.node.rep_call.failed:
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        safe_name = request.node.name.replace("/", "_").replace("\\", "_")
        path = os.path.join(SCREENSHOT_DIR, f"{safe_name}.png")
        try:
            d.save_screenshot(path)
        except Exception:
            pass
    d.quit()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


@pytest.fixture
def page(driver, base_url):
    return BasePage(driver, base_url, timeout=EXPLICIT_WAIT)


@pytest.fixture
def header(driver, page):
    return AppHeader(driver, page.wait)


@pytest.fixture
def toast(page):
    return Toast(page.wait)
