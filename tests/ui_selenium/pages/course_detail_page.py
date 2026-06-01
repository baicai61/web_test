from selenium.webdriver.common.by import By

from tests.ui_selenium.pages.base_page import BasePage


class CourseDetailPage(BasePage):
    VIDEO = (By.CSS_SELECTOR, "video.player, video")
    ADD_CART_BTN = (By.CSS_SELECTOR, "button.action-btn")
    BUY_BTN = (By.CSS_SELECTOR, "button.buy-btn")
    TRIAL_TAG = (By.CSS_SELECTOR, ".trial-tag, .purchased-tag")

    def open_course(self, course_id: int):
        self.open(f"/courses/{course_id}")
        self.wait_visible(self.VIDEO)

    def wait_player_ready(self):
        self.wait_visible(self.VIDEO)
        self.wait.until(
            lambda d: d.execute_script(
                "const v = document.querySelector('video'); return v && v.readyState >= 1;"
            )
        )

    def add_to_cart(self):
        buttons = self.driver.find_elements(*self.ADD_CART_BTN)
        for btn in buttons:
            if "\u52a0\u5165\u8d2d\u7269\u8f66" in btn.text:
                self.wait.until(lambda _: btn.is_displayed() and btn.is_enabled())
                btn.click()
                return
        raise AssertionError("Add-to-cart button not found")

    def has_trial_or_purchased_tag(self) -> bool:
        elements = self.driver.find_elements(*self.TRIAL_TAG)
        return any(el.is_displayed() for el in elements)
