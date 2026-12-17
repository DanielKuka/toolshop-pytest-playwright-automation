from playwright.sync_api import expect

from pages.base_page import BasePage


class HomePage(BasePage):
    path = "/"

    def __init__(self, page):
        super().__init__(page)
        self.search_input = self.tid("search-query")
        self.search_button = self.tid("search-submit")
        self.sort = self.tid("sort")
        self.cards = page.locator("a.card")
        self.names = self.tid("product-name")
        self.prices = self.tid("product-price")
        self.next_page = page.locator("a[aria-label='Next']")

    def open(self):
        super().open()
        expect(self.cards.first).to_be_visible()
        return self

    def search(self, term: str):
        self.search_input.fill(term)
        self.search_button.click()
        return self

    def sort_by(self, label: str):
        # the app queries the catalog with the non-standard HTTP method QUERY (sort goes in the body)
        with self.page.expect_response(lambda r: r.url.endswith("/products") and r.request.method == "QUERY"):
            self.sort.select_option(label=label)
        return self

    def filter_category(self, name: str):
        self.page.get_by_label(name, exact=True).check()
        return self

    def product_names(self) -> list[str]:
        return [t.strip() for t in self.names.all_inner_texts()]

    def product_prices(self) -> list[float]:
        return [float(t.replace("$", "").strip()) for t in self.prices.all_inner_texts()]

    def open_product(self, name: str):
        self.cards.filter(has_text=name).first.click()
