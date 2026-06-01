from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


class AppHeader:
    NAV_LINK = "//nav//a[contains(@class,'nav-link') and normalize-space(text())='{label}']"
    USERNAME = (By.CSS_SELECTOR, ".username")
    LOGIN_BTN = (By.CSS_SELECTOR, ".btn-login")
    MOBILE_MENU_BTN = (By.CSS_SELECTOR, ".menu-btn")
    MOBILE_LINK = "//div[contains(@class,'mobile-menu')]//a[text()='{label}']"

    def __init__(self, driver, wait):
        self.driver = driver
        self.wait = wait

    def _is_mobile(self) -> bool:
        nav = self.driver.find_elements(By.CSS_SELECTOR, "nav.nav")
        if not nav:
            return True
        return not nav[0].is_displayed()

    def nav_to(self, label: str):
        if self._is_mobile():
            menu_btn = self.wait.until(EC.element_to_be_clickable(self.MOBILE_MENU_BTN))
            menu_btn.click()
            link = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, self.MOBILE_LINK.format(label=label)))
            )
        else:
            link = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, self.NAV_LINK.format(label=label)))
            )
        link.click()

    def is_logged_in_as(self, username: str) -> bool:
        try:
            el = self.driver.find_element(*self.USERNAME)
            return username in el.text
        except Exception:
            return False
