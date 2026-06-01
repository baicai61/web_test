from selenium.webdriver.common.by import By

from tests.ui_selenium.pages.base_page import BasePage


class HomePage(BasePage):
    BRAND = (By.CSS_SELECTOR, ".brand-name")
    EXPLORE_BTN = (By.CSS_SELECTOR, ".hero-actions .btn-primary")

    def open_home(self):
        self.open("/")
        self.wait_visible(self.BRAND)

    def click_explore_courses(self):
        self.wait_clickable(self.EXPLORE_BTN).click()
