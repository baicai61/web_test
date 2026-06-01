"""前端冒烟：关键页面可访问、核心文案与导航存在。"""

import re

import pytest

pytestmark = [pytest.mark.e2e, pytest.mark.smoke]


def _wait_visible(locator, timeout: int = 10000):
    locator.first.wait_for(state="visible", timeout=timeout)


def test_home_page(page, base_url):
    page.goto(base_url)
    page.wait_for_load_state("domcontentloaded")
    _wait_visible(page.get_by_text("考公学堂"))
    assert page.get_by_role("button", name=re.compile("探索全部课程")).is_visible()


def test_navigate_to_courses(page, base_url):
    page.goto(base_url)
    page.get_by_role("link", name="全部课程").first.click()
    page.wait_for_url("**/courses", timeout=10000)
    _wait_visible(page.locator("h1").filter(has_text="全部课程"))


def test_navigate_to_practice(page, base_url):
    page.goto(base_url)
    page.get_by_role("link", name="智能刷题").first.click()
    page.wait_for_url("**/practice", timeout=10000)
    _wait_visible(page.locator("h2.title, h2").filter(has_text="智能刷题"))


def test_login_page(page, base_url):
    page.goto(f"{base_url}/login")
    _wait_visible(page.locator("h2").filter(has_text="欢迎回来"))
    assert page.locator('input[placeholder="demo"]').is_visible()


def test_register_page(page, base_url):
    page.goto(f"{base_url}/register")
    _wait_visible(page.locator("h2").filter(has_text="创建账号"))


def test_course_detail_trial(page, base_url):
    page.goto(f"{base_url}/courses/1")
    page.wait_for_load_state("networkidle")
    _wait_visible(page.locator("video"))
    assert page.get_by_text(re.compile("试看|已购")).first.is_visible()
