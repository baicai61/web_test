from selenium.webdriver.common.by import By

from tests.ui_selenium.pages.base_page import BasePage


class PracticePage(BasePage):
    TITLE = (By.CSS_SELECTOR, "h2.title")
    CAT_ITEM = (By.CSS_SELECTOR, ".cat-item")
    START_BTN = (By.CSS_SELECTOR, ".quiz-start .btn-primary")
    STEM = (By.CSS_SELECTOR, "h3.stem")

    def open_practice(self):
        self.open("/practice")
        self.wait_visible(self.TITLE)

    def select_first_category(self):
        self.wait_clickable(self.CAT_ITEM).click()

    def start_quiz(self):
        btn = self.wait_clickable(self.START_BTN)
        btn.click()
        self.wait_visible(self.STEM)

    def wait_stem_visible(self):
        self.wait_visible(self.STEM)
