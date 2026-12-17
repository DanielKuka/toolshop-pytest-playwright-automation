import pytest

from api_client.models import Brand, Category, Product, ProductPage

pytestmark = pytest.mark.api


@pytest.mark.smoke
def test_products_list_matches_contract(api):
    response = api.get_products(page=1)

    assert response.status_code == 200
    page = ProductPage.model_validate(response.json())
    assert page.current_page == 1
    assert 0 < len(page.data) <= page.per_page
    assert page.total >= len(page.data)


def test_pagination_returns_different_pages(api):
    first = api.get_products(page=1).json()["data"]
    second = api.get_products(page=2).json()["data"]

    assert {p["id"] for p in first}.isdisjoint({p["id"] for p in second})


@pytest.mark.parametrize("direction", ["asc", "desc"])
def test_sort_by_price(api, direction):
    prices = [p["price"] for p in api.get_products(sort=f"price,{direction}").json()["data"]]

    assert prices == sorted(prices, reverse=(direction == "desc"))


def test_get_product_by_id(api, any_product):
    response = api.get_product(any_product["id"])

    assert response.status_code == 200
    product = Product.model_validate(response.json())
    assert product.id == any_product["id"]
    assert product.price > 0


def test_unknown_product_returns_404(api):
    assert api.get_product("00000000000000000000000000").status_code == 404


def test_search_finds_matching_products(api):
    response = api.search_products("pliers")

    assert response.status_code == 200
    names = [p["name"].lower() for p in response.json()["data"]]
    assert names, "search for 'pliers' returned nothing"
    assert all("pliers" in n for n in names)


def test_search_without_match_returns_empty(api):
    body = api.search_products("zzz-no-such-product-zzz").json()

    assert body["data"] == []
    assert body["total"] == 0


def test_filter_by_category(api):
    category = Category.model_validate(api.get_categories().json()[0])
    response = api.get_products(**{"by_category": category.id})

    assert response.status_code == 200
    products = ProductPage.model_validate(response.json()).data
    assert all(p.category.id == category.id for p in products)


def test_brands_and_categories_contract(api):
    brands = api.get_brands().json()
    categories = api.get_categories().json()

    assert brands and categories
    for item in brands:
        Brand.model_validate(item)
    for item in categories:
        Category.model_validate(item)
