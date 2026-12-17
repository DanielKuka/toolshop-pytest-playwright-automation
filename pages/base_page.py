from playwright.sync_api import Locator, Page, expect


class BasePage:
    path = "/"

    def __init__(self, page: Page):
        self.page = page
        self.nav_sign_in = page.get_by_test_id("nav-sign-in")
        self.nav_cart = page.get_by_test_id("nav-cart")
        self.nav_menu = page.get_by_test_id("nav-menu")
        self.toast = page.get_by_role("alert")

    def open(self):
        self.page.goto(self.path)
        return self

    def tid(self, test_id: str) -> Locator:
        return self.page.get_by_test_id(test_id)

    def expect_toast(self, text: str):
        expect(self.toast.filter(has_text=text).first).to_be_visible()
