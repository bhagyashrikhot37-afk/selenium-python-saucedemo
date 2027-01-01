"""
End-to-end tests for SauceDemo (https://www.saucedemo.com).

Flow covered:
  1. Login (valid + invalid credentials)
  2. Add first product to cart
  3. Full checkout (info → summary → complete)
"""

import pytest

from pages.login_page import LoginPage
from pages.inventory_page import InventoryPage
from pages.cart_page import CartPage
from pages.checkout_page import (
    CheckoutStepOnePage,
    CheckoutStepTwoPage,
    CheckoutCompletePage,
)

# ---------------------------------------------------------------------------
# Test data
# ---------------------------------------------------------------------------
VALID_USER = "standard_user"
VALID_PASS = "secret_sauce"
LOCKED_USER = "locked_out_user"

CUSTOMER_FIRST = "Jane"
CUSTOMER_LAST = "Doe"
CUSTOMER_POSTAL = "10001"


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestLogin:
    def test_valid_login(self, browser):
        """Successful login redirects to the inventory page."""
        login = LoginPage(browser)
        login.open().login(VALID_USER, VALID_PASS)
        assert login.is_logged_in(), (
            f"Expected URL to contain '/inventory', got: {browser.current_url}"
        )

    def test_locked_user_shows_error(self, browser):
        """Locked-out user sees a meaningful error message."""
        login = LoginPage(browser)
        login.open().login(LOCKED_USER, VALID_PASS)
        error = login.error_message()
        assert "locked out" in error.lower(), f"Unexpected error text: {error}"

    def test_wrong_password_shows_error(self, browser):
        """Wrong credentials produce an error – login is NOT granted."""
        login = LoginPage(browser)
        login.open().login(VALID_USER, "wrong_password")
        error = login.error_message()
        assert error, "Expected an error message but got none."
        assert not login.is_logged_in(), "Should not be logged in with wrong password."

    def test_empty_username_shows_error(self, browser):
        """Submitting empty credentials shows a validation error."""
        login = LoginPage(browser)
        login.open().login("", "")
        error = login.error_message()
        assert "username is required" in error.lower(), f"Unexpected error: {error}"


class TestAddToCart:
    def test_add_item_updates_badge(self, browser):
        """Adding an item increments the cart badge to 1."""
        LoginPage(browser).open().login(VALID_USER, VALID_PASS)
        inventory = InventoryPage(browser)
        inventory.add_first_item_to_cart()
        badge = inventory.cart_badge_count()
        assert badge == 1, f"Expected cart badge '1', got '{badge}'"

    def test_added_item_appears_in_cart(self, browser):
        """The product added on the inventory page is present in the cart."""
        LoginPage(browser).open().login(VALID_USER, VALID_PASS)
        inventory = InventoryPage(browser)
        product_name = inventory.add_first_item_to_cart()
        inventory.go_to_cart()

        cart = CartPage(browser)
        items_in_cart = cart.item_names()
        assert product_name in items_in_cart, (
            f"'{product_name}' not found in cart. Cart contains: {items_in_cart}"
        )


class TestCheckout:
    def test_full_checkout_flow(self, browser):
        """
        Complete end-to-end flow:
          login → add to cart → cart → checkout info →
          checkout overview → order complete.
        """
        # 1. Login
        LoginPage(browser).open().login(VALID_USER, VALID_PASS)

        # 2. Add first product to cart
        inventory = InventoryPage(browser)
        product_name = inventory.add_first_item_to_cart()
        inventory.go_to_cart()

        # 3. Cart – verify item and proceed
        cart = CartPage(browser)
        assert product_name in cart.item_names(), "Product missing from cart."
        cart.proceed_to_checkout()

        # 4. Checkout step 1 – customer information
        step_one = CheckoutStepOnePage(browser)
        step_one.fill_info(CUSTOMER_FIRST, CUSTOMER_LAST, CUSTOMER_POSTAL)

        # 5. Checkout step 2 – order summary
        step_two = CheckoutStepTwoPage(browser)
        assert product_name in step_two.item_names(), "Product missing from order summary."
        total = step_two.total_label()
        assert total.startswith("Total:"), f"Unexpected total label: {total}"
        step_two.finish()

        # 6. Confirmation page
        complete = CheckoutCompletePage(browser)
        header = complete.header_text()
        assert "thank you" in header.lower(), f"Unexpected confirmation header: {header}"

    def test_checkout_missing_info_shows_error(self, browser):
        """Proceeding without filling in customer info shows an error."""
        LoginPage(browser).open().login(VALID_USER, VALID_PASS)

        inventory = InventoryPage(browser)
        inventory.add_first_item_to_cart()
        inventory.go_to_cart()

        CartPage(browser).proceed_to_checkout()

        step_one = CheckoutStepOnePage(browser)
        step_one.fill_info("", "", "")  # All fields blank
        error = step_one.error_message()
        assert error, "Expected a validation error but got none."
