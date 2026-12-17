from playwright.sync_api import expect

from pages.base_page import BasePage


class CartPage(BasePage):
    path = "/checkout"

    def __init__(self, page):
        super().__init__(page)
        self.rows = page.locator("table tbody tr")
        self.titles = self.tid("product-title")
        self.quantities = self.tid("product-quantity")
        self.total = self.tid("cart-total")
        self.proceed = self.tid("proceed-1")

    def expect_items(self, count: int):
        expect(self.titles).to_have_count(count)

    def total_value(self) -> float:
        return float(self.total.inner_text().replace("$", "").strip())

    def set_quantity(self, row: int, qty: int):
        field = self.quantities.nth(row)
        field.fill(str(qty))
        field.blur()
        return self
