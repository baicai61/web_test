from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


class Toast:
    MESSAGE = (By.CSS_SELECTOR, ".el-message .el-message__content")

    def __init__(self, wait):
        self.wait = wait

    def wait_for_text(self, text_part: str):
        el = self.wait.until(EC.visibility_of_element_located(self.MESSAGE))
        assert text_part in el.text, f"Expected toast containing '{text_part}', got: {el.text}"
        return el
