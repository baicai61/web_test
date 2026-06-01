from selenium.webdriver.common.by import By

from tests.ui_selenium.pages.base_page import BasePage


class MyCoursesPage(BasePage):
    TITLE = (By.CSS_SELECTOR, "h2.title")

    def open_my_courses(self):
        self.open("/my-courses")
        self.wait_visible(self.TITLE)

    def wait_loaded(self):
        self.wait_skeleton_gone()
        self.wait_visible(self.TITLE)
