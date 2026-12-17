import re

from playwright.sync_api import expect

from pages.base_page import BasePage


class AccountPage(BasePage):
    path = "/account"

    def expect_logged_in(self, first_name: str | None = None):
        expect(self.page).to_have_url(re.compile(r"/account$"))
        expect(self.tid("page-title")).to_have_text("My account")
        if first_name:
            expect(self.nav_menu).to_contain_text(first_name)
