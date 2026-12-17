import pytest
from playwright.sync_api import expect

from pages.cart_page import CartPage
from pages.home_page import HomePage
from pages.product_page import ProductPage

pytestmark = pytest.mark.ui


def _add_first_product(page) -> str:
    home = HomePage(page).open()
    name = home.product_names()[0]
    home.open_product(name)
    ProductPage(page).add_to_cart()
    return name


@pytest.mark.smoke
def test_add_product_to_cart(page):
    name = _add_first_product(page)

    page.get_by_test_id("nav-cart").click()
    cart = CartPage(page)
    cart.expect_items(1)
    expect(cart.titles.first).to_contain_text(name)


def test_cart_total_follows_quantity(page):
    _add_first_product(page)
    page.get_by_test_id("nav-cart").click()
    cart = CartPage(page)
    expect(cart.total).to_be_visible()
    single_total = cart.total_value()

    cart.set_quantity(0, 3)

    expect(cart.total).to_have_text(f"${single_total * 3:.2f}")


def test_cart_badge_counts_items(page):
    _add_first_product(page)

    expect(page.get_by_test_id("cart-quantity")).to_have_text("1")
