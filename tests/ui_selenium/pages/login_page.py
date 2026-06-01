from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from tests.ui_selenium.pages.base_page import BasePage


class LoginPage(BasePage):
    USERNAME = (By.CSS_SELECTOR, ".form-card input.el-input__inner")
    PASSWORD = (By.CSS_SELECTOR, '.form-card input[type="password"]')
    SUBMIT = (By.CSS_SELECTOR, "button.submit-btn")
    TITLE = (By.XPATH, "//h2[contains(text(),'\u6b22\u8fce\u56de\u6765')]")

    def open_login(self):
        self.open("/login")
        self.wait_visible(self.TITLE)

    def fill_credentials(self, username: str, password: str):
        user_el = self.wait_visible(self.USERNAME)
        user_el.click()
        user_el.send_keys(Keys.CONTROL, "a")
        user_el.send_keys(username)
        pwd_el = self.driver.find_element(*self.PASSWORD)
        pwd_el.click()
        pwd_el.send_keys(Keys.CONTROL, "a")
        pwd_el.send_keys(password)

    def submit(self):
        self.wait_clickable(self.SUBMIT).click()

    def login(self, username: str, password: str):
        self.fill_credentials(username, password)
        self.submit()
        self.wait_token_in_local_storage()
