"""Page Object for the SauceDemo cart screen."""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class CartPage:
    _CART_ITEMS = (By.CLASS_NAME, "cart_item")
    _ITEM_NAMES = (By.CLASS_NAME, "inventory_item_name")
    _CHECKOUT_BTN = (By.ID, "checkout")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    def item_names(self) -> list[str]:
        self.wait.until(EC.presence_of_element_located(self._CART_ITEMS))
        return [el.text for el in self.driver.find_elements(*self._ITEM_NAMES)]

    def proceed_to_checkout(self):
        self.driver.find_element(*self._CHECKOUT_BTN).click()
