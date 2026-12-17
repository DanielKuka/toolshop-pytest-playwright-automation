import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_home_page_shows_products(page):
    home = HomePage(page).open()

    expect(home.cards.first).to_be_visible()
    assert len(home.product_names()) > 0


def test_search_shows_only_matching_products(page):
    home = HomePage(page).open().search("pliers")

    expect(home.page.get_by_test_id("search_completed")).to_be_visible()
    names = home.product_names()
    assert names and all("pliers" in n.lower() for n in names)


def test_search_without_results_shows_message(page):
    home = HomePage(page).open().search("zzz-no-such-product-zzz")

    expect(page.get_by_test_id("no-results")).to_be_visible()
    expect(home.cards).to_have_count(0)


@pytest.mark.parametrize("label, descending", [("Price (Low - High)", False), ("Price (High - Low)", True)])
def test_sort_by_price(page, label, descending):
    home = HomePage(page).open().sort_by(label)

    prices = home.product_prices()
    assert prices == sorted(prices, reverse=descending)


def test_product_details_page_matches_listing(page):
    home = HomePage(page).open()
    name = home.product_names()[0]

    home.open_product(name)

    from pages.product_page import ProductPage
    ProductPage(page).expect_loaded(name)
