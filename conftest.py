"""
conftest.py – shared pytest fixtures for the SauceDemo automation suite.

Driver management: Selenium 4.6+ ships selenium-manager, which auto-downloads
the correct ChromeDriver for the current platform and Chrome version.
Passing no Service (or an empty Service()) lets selenium-manager handle it.
"""

import pytest
from selenium import webdriver


def pytest_addoption(parser):
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Run Chrome in headless mode",
    )


@pytest.fixture(scope="session")
def browser(request):
    """Create a single Chrome WebDriver instance for the whole session."""
    options = webdriver.ChromeOptions()
    if request.config.getoption("--headless"):
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,900")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    # selenium-manager (built into Selenium ≥4.6) resolves ChromeDriver automatically
    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(10)

    yield driver

    driver.quit()
