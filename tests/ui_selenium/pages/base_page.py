"""Base page object."""

from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    def __init__(self, driver, base_url: str, timeout: int = 15):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(driver, timeout)

    def open(self, path: str = "/"):
        self.driver.get(f"{self.base_url}{path}")

    def wait_visible(self, locator: tuple):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def wait_present(self, locator: tuple):
        return self.wait.until(EC.presence_of_element_located(locator))

    def wait_clickable(self, locator: tuple):
        return self.wait.until(EC.element_to_be_clickable(locator))

    def wait_url_contains(self, fragment: str):
        return self.wait.until(EC.url_contains(fragment))

    def wait_token_in_local_storage(self):
        self.wait.until(
            lambda d: d.execute_script("return !!localStorage.getItem('token');")
        )

    def wait_skeleton_gone(self):
        self.wait.until(
            EC.invisibility_of_element_located(("css selector", ".el-skeleton"))
        )
