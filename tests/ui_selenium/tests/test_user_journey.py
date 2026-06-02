"""Selenium user journey tests."""

import pytest

from tests.ui_selenium.config import DEMO_PASS, DEMO_USER
from tests.ui_selenium.pages.base_page import BasePage
from tests.ui_selenium.pages.cart_page import CartPage
from tests.ui_selenium.pages.course_detail_page import CourseDetailPage
from tests.ui_selenium.pages.login_page import LoginPage
from tests.ui_selenium.pages.my_courses_page import MyCoursesPage
from tests.ui_selenium.pages.practice_page import PracticePage

pytestmark = [pytest.mark.e2e, pytest.mark.selenium]

MSG_ADDED_CART = "\u5df2\u52a0\u5165\u8d2d\u7269\u8f66"
MSG_PAY_SUCCESS = "\u652f\u4ed8\u6210\u529f"


def _login(driver, base_url):
    login = LoginPage(driver, base_url)
    login.open_login()
    login.login(DEMO_USER, DEMO_PASS)


def test_login_and_view_my_courses(driver, base_url):
    _login(driver, base_url)
    my = MyCoursesPage(driver, base_url)
    my.open_my_courses()
    my.wait_loaded()


def test_practice_flow(driver, base_url):
    _login(driver, base_url)
    practice = PracticePage(driver, base_url)
    practice.open_practice()
    practice.select_first_category()
    practice.start_quiz()
    practice.wait_stem_visible()


def test_add_to_cart_from_course(driver, base_url, toast):
    _login(driver, base_url)
    detail = CourseDetailPage(driver, base_url)
    detail.open_course(2)
    detail.add_to_cart()
    toast.wait_for_text(MSG_ADDED_CART)


def test_checkout_from_cart(driver, base_url, toast):
    _login(driver, base_url)
    detail = CourseDetailPage(driver, base_url)
    detail.open_course(2)
    detail.add_to_cart()
    toast.wait_for_text(MSG_ADDED_CART)

    cart = CartPage(driver, base_url)
    cart.open_cart()
    cart.checkout_all()
    toast.wait_for_text(MSG_PAY_SUCCESS)
    BasePage(driver, base_url).wait_url_contains("/my-courses")
