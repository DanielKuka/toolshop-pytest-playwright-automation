import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage
from pages.product_page import ProductPage

pytestmark = [pytest.mark.ui, pytest.mark.e2e]


def test_logged_in_user_can_pay_cash_on_delivery(auth_page):
    """Setup via API (user + token), the journey itself via UI."""
    home = HomePage(auth_page).open()
    home.open_product(home.product_names()[0])
    ProductPage(auth_page).add_to_cart()

    auth_page.get_by_test_id("nav-cart").click()
    auth_page.get_by_test_id("proceed-1").click()      # cart -> sign-in step (already authenticated)
    auth_page.get_by_test_id("proceed-2").click()      # billing address (registered with the user)
    auth_page.get_by_test_id("proceed-3").click()      # -> payment
    auth_page.get_by_test_id("payment-method").select_option("Cash on Delivery")
    auth_page.get_by_test_id("finish").click()

    expect(auth_page.get_by_test_id("payment-success-message")).to_contain_text("Payment was successful")
