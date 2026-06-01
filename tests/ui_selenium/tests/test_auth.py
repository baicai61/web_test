"""Selenium authentication UI tests."""

import uuid

import pytest

from tests.ui_selenium.config import DEMO_PASS, DEMO_USER
from tests.ui_selenium.pages.base_page import BasePage
from tests.ui_selenium.pages.login_page import LoginPage
from tests.ui_selenium.pages.register_page import RegisterPage

pytestmark = [pytest.mark.e2e, pytest.mark.selenium]


def test_login_success(driver, base_url, header):
    LoginPage(driver, base_url).open_login()
    LoginPage(driver, base_url).login(DEMO_USER, DEMO_PASS)
    assert header.is_logged_in_as(DEMO_USER)


def test_login_redirects_guest_from_cart(driver, base_url):
    BasePage(driver, base_url).open("/cart")
    BasePage(driver, base_url).wait_url_contains("/login")
    LoginPage(driver, base_url).wait_visible(LoginPage.TITLE)


def test_register_success(driver, base_url, header):
    username = f"ui_{uuid.uuid4().hex[:8]}"
    reg = RegisterPage(driver, base_url)
    reg.open_register()
    reg.register(username, "Test123456")
    assert header.is_logged_in_as(username)
