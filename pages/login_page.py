from playwright.sync_api import expect

from pages.base_page import BasePage


class LoginPage(BasePage):
    path = "/auth/login"

    def __init__(self, page):
        super().__init__(page)
        self.email = self.tid("email")
        self.password = self.tid("password")
        self.submit = self.tid("login-submit")
        self.error = self.tid("login-error")
        self.email_error = self.tid("email-error")
        self.password_error = self.tid("password-error")
        self.register_link = self.tid("register-link")

    def open(self):
        super().open()
        expect(self.submit).to_be_visible()
        return self

    def login(self, email: str, password: str):
        self.email.fill(email)
        self.password.fill(password)
        self.submit.click()
        return self
