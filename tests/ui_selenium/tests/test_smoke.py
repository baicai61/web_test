"""Selenium smoke tests."""

import pytest

from tests.ui_selenium.pages.course_detail_page import CourseDetailPage
from tests.ui_selenium.pages.course_list_page import CourseListPage
from tests.ui_selenium.pages.home_page import HomePage
from tests.ui_selenium.pages.login_page import LoginPage
from tests.ui_selenium.pages.practice_page import PracticePage
from tests.ui_selenium.pages.register_page import RegisterPage

pytestmark = [pytest.mark.e2e, pytest.mark.selenium, pytest.mark.smoke]

NAV_COURSES = "\u5168\u90e8\u8bfe\u7a0b"
NAV_PRACTICE = "\u667a\u80fd\u5237\u9898"


def test_home_page(driver, base_url):
    home = HomePage(driver, base_url)
    home.open_home()
    assert driver.find_element(*HomePage.EXPLORE_BTN).is_displayed()


def test_navigate_to_courses(driver, base_url, header):
    HomePage(driver, base_url).open_home()
    header.nav_to(NAV_COURSES)
    courses = CourseListPage(driver, base_url)
    courses.wait_visible(CourseListPage.TITLE)
    courses.wait_courses_loaded()


def test_navigate_to_practice(driver, base_url, header):
    HomePage(driver, base_url).open_home()
    header.nav_to(NAV_PRACTICE)
    PracticePage(driver, base_url).wait_visible(PracticePage.TITLE)


def test_login_page(driver, base_url):
    login = LoginPage(driver, base_url)
    login.open_login()
    assert driver.find_element(*LoginPage.USERNAME).is_displayed()


def test_register_page(driver, base_url):
    reg = RegisterPage(driver, base_url)
    reg.open_register()
    assert driver.find_element(*RegisterPage.TITLE).is_displayed()


def test_course_detail_trial(driver, base_url):
    detail = CourseDetailPage(driver, base_url)
    detail.open_course(1)
    assert detail.has_trial_or_purchased_tag()
