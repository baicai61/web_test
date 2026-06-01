from selenium.webdriver.common.by import By

from tests.ui_selenium.pages.base_page import BasePage


class CourseListPage(BasePage):
    TITLE = (By.CSS_SELECTOR, ".courses-page h1")
    COURSE_GRID = (By.CSS_SELECTOR, ".course-grid")

    def open_courses(self):
        self.open("/courses")
        self.wait_visible(self.TITLE)

    def wait_courses_loaded(self):
        self.wait_visible(self.COURSE_GRID)
