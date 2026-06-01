from selenium.webdriver.common.by import By

from tests.ui_selenium.pages.base_page import BasePage


class CartPage(BasePage):
    TITLE = (By.CSS_SELECTOR, "h2.title")
    CHECKOUT_ALL = (By.CSS_SELECTOR, ".checkout-all")
    EMPTY_BROWSE = (By.CSS_SELECTOR, ".empty-state .btn-primary")

    def open_cart(self):
        self.open("/cart")
        self.wait_visible(self.TITLE)

    def checkout_all(self):
        self.wait_clickable(self.CHECKOUT_ALL).click()
