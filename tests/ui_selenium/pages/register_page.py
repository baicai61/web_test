from selenium.webdriver.common.by import By

from tests.ui_selenium.pages.base_page import BasePage


class RegisterPage(BasePage):
    TITLE = (By.XPATH, "//h2[contains(text(),'\u521b\u5efa\u8d26\u53f7')]")
    USERNAME = (By.CSS_SELECTOR, ".form-card input.el-input__inner")
    PASSWORD = (By.CSS_SELECTOR, 'input[type="password"]')
    SUBMIT = (By.CSS_SELECTOR, "button.submit-btn")

    def open_register(self):
        self.open("/register")
        self.wait_visible(self.TITLE)

    def register(self, username: str, password: str, phone: str = ""):
        inputs = self.driver.find_elements(By.CSS_SELECTOR, ".form-card input.el-input__inner")
        user_el = inputs[0]
        user_el.clear()
        user_el.send_keys(username)
        if phone and len(inputs) > 1:
            inputs[1].send_keys(phone)
        pwd_el = self.driver.find_element(*self.PASSWORD)
        pwd_el.send_keys(password)
        self.wait_clickable(self.SUBMIT).click()
        self.wait_token_in_local_storage()
