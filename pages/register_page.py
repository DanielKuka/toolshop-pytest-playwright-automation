from playwright.sync_api import expect

from pages.base_page import BasePage
from utils.data_builders import UserData


class RegisterPage(BasePage):
    path = "/auth/register"

    def __init__(self, page):
        super().__init__(page)
        self.submit = self.tid("register-submit")

    def open(self):
        super().open()
        expect(self.tid("register-form")).to_be_visible()
        return self

    def register(self, user: UserData):
        self.tid("first-name").fill(user.first_name)
        self.tid("last-name").fill(user.last_name)
        self.tid("dob").fill(user.dob)
        self.tid("street").fill(user.street)
        self.tid("postal_code").fill(user.postal_code)
        self.tid("house_number").fill(user.house_number)
        self.tid("city").fill(user.city)
        self.tid("state").fill(user.state)
        self.tid("country").select_option(user.country)
        self.tid("phone").fill(user.phone)
        self.tid("email").fill(user.email)
        self.tid("password").fill(user.password)
        self.submit.click()
        return self
