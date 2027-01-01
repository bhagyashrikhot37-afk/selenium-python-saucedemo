"""Page Objects for the SauceDemo two-step checkout flow."""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class CheckoutStepOnePage:
    """Checkout step 1 – customer information."""

    _FIRST_NAME = (By.ID, "first-name")
    _LAST_NAME = (By.ID, "last-name")
    _POSTAL_CODE = (By.ID, "postal-code")
    _CONTINUE_BTN = (By.ID, "continue")
    _ERROR_MSG = (By.CSS_SELECTOR, "[data-test='error']")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    def fill_info(self, first: str, last: str, postal: str):
        self.wait.until(EC.visibility_of_element_located(self._FIRST_NAME)).send_keys(first)
        self.driver.find_element(*self._LAST_NAME).send_keys(last)
        self.driver.find_element(*self._POSTAL_CODE).send_keys(postal)
        self.driver.find_element(*self._CONTINUE_BTN).click()

    def error_message(self) -> str:
        return self.wait.until(EC.visibility_of_element_located(self._ERROR_MSG)).text


class CheckoutStepTwoPage:
    """Checkout step 2 – order summary / overview."""

    _ITEM_NAMES = (By.CLASS_NAME, "inventory_item_name")
    _TOTAL_LABEL = (By.CLASS_NAME, "summary_total_label")
    _FINISH_BTN = (By.ID, "finish")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    def item_names(self) -> list[str]:
        self.wait.until(EC.presence_of_element_located(self._FINISH_BTN))
        return [el.text for el in self.driver.find_elements(*self._ITEM_NAMES)]

    def total_label(self) -> str:
        return self.driver.find_element(*self._TOTAL_LABEL).text

    def finish(self):
        self.driver.find_element(*self._FINISH_BTN).click()


class CheckoutCompletePage:
    """Checkout complete / thank-you page."""

    _HEADER = (By.CLASS_NAME, "complete-header")
    _TEXT = (By.CLASS_NAME, "complete-text")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    def header_text(self) -> str:
        return self.wait.until(EC.visibility_of_element_located(self._HEADER)).text

    def complete_text(self) -> str:
        return self.driver.find_element(*self._TEXT).text
