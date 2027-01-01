"""Page Object for the SauceDemo login screen."""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = "https://www.saucedemo.com"


class LoginPage:
    _USERNAME = (By.ID, "user-name")
    _PASSWORD = (By.ID, "password")
    _LOGIN_BTN = (By.ID, "login-button")
    _ERROR_MSG = (By.CSS_SELECTOR, "[data-test='error']")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    def open(self):
        self.driver.get(BASE_URL)
        return self

    def login(self, username: str, password: str):
        self.wait.until(EC.visibility_of_element_located(self._USERNAME)).send_keys(username)
        self.driver.find_element(*self._PASSWORD).send_keys(password)
        self.driver.find_element(*self._LOGIN_BTN).click()
        return self

    def error_message(self) -> str:
        return self.wait.until(EC.visibility_of_element_located(self._ERROR_MSG)).text

    def is_logged_in(self) -> bool:
        return "/inventory" in self.driver.current_url
