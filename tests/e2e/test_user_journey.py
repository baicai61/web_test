"""E2E 用户旅程：登录 → 浏览课程 → 刷题 → 购课（Mock）。"""

import re

import pytest

pytestmark = pytest.mark.e2e

DEMO_USER = "demo"
DEMO_PASS = "123456"


def _login(page, base_url: str):
    page.goto(f"{base_url}/login")
    page.wait_for_load_state("domcontentloaded")
    page.locator('input[placeholder="demo"]').fill(DEMO_USER)
    page.locator('input[type="password"]').fill(DEMO_PASS)
    page.locator("button.submit-btn").click()
    page.wait_for_function(
        "() => !!localStorage.getItem('token')",
        timeout=15000,
    )


def test_login_and_view_my_courses(page, base_url):
    _login(page, base_url)
    page.goto(f"{base_url}/my-courses")
    page.wait_for_url("**/my-courses", timeout=10000)
    page.locator("h2").filter(has_text="我的学习").first.wait_for(state="visible", timeout=10000)


def test_practice_flow(page, base_url):
    _login(page, base_url)
    page.goto(f"{base_url}/practice")
    page.wait_for_load_state("networkidle")
    start_btn = page.get_by_role("button", name="开始练习")
    start_btn.wait_for(state="visible", timeout=10000)
    start_btn.click()
    page.get_by_role("button", name="开始答题").click()
    page.wait_for_url("**/practice/session**", timeout=10000)
    page.locator("p.stem").first.wait_for(state="visible", timeout=10000)


def test_add_to_cart_from_course(page, base_url):
    _login(page, base_url)
    page.goto(f"{base_url}/courses/2")
    page.wait_for_load_state("networkidle")
    page.get_by_role("button", name=re.compile("加入购物车")).click()
    page.locator(".el-message").filter(has_text=re.compile("已加入购物车|成功")).first.wait_for(
        state="visible",
        timeout=10000,
    )
