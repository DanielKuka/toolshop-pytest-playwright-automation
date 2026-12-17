import pytest

pytestmark = pytest.mark.api


def test_cart_add_product_flow(api, any_product):
    created = api.create_cart()
    assert created.status_code == 201
    cart_id = created.json()["id"]

    added = api.add_to_cart(cart_id, any_product["id"], quantity=2)
    assert added.status_code == 200

    cart = api.get_cart(cart_id).json()
    items = cart["cart_items"]
    assert len(items) == 1
    assert items[0]["product"]["id"] == any_product["id"]
    assert items[0]["quantity"] == 2
