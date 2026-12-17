from playwright.sync_api import expect

from pages.base_page import BasePage


class ProductPage(BasePage):
    def __init__(self, page):
        super().__init__(page)
        self.name = self.tid("product-name")
        self.unit_price = self.tid("unit-price")
        self.quantity = self.tid("quantity")
        self.add_to_cart_button = self.tid("add-to-cart")

    def set_quantity(self, qty: int):
        self.quantity.fill(str(qty))
        return self

    def add_to_cart(self):
        self.add_to_cart_button.click()
        self.expect_toast("Product added to shopping cart")
        return self

    def expect_loaded(self, name: str):
        expect(self.name).to_have_text(name)
