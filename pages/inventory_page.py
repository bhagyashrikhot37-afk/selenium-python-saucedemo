"""Page Object for the SauceDemo inventory / product listing screen."""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class InventoryPage:
    _PRODUCT_NAMES = (By.CLASS_NAME, "inventory_item_name")
    _ADD_TO_CART_BTN = (By.CSS_SELECTOR, "[data-test^='add-to-cart']")
    _CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")
    _CART_LINK = (By.CLASS_NAME, "shopping_cart_link")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    def add_first_item_to_cart(self) -> str:
        """Clicks 'Add to cart' for the first product and returns its name."""
        self.wait.until(EC.visibility_of_all_elements_located(self._PRODUCT_NAMES))
        product_name = self.driver.find_elements(*self._PRODUCT_NAMES)[0].text
        self.driver.find_elements(*self._ADD_TO_CART_BTN)[0].click()
        return product_name

    def cart_badge_count(self) -> int:
        badges = self.driver.find_elements(*self._CART_BADGE)
        return int(badges[0].text) if badges else 0

    def go_to_cart(self):
        self.driver.find_element(*self._CART_LINK).click()
