import re

import pytest
from playwright.sync_api import expect

from pages.account_page import AccountPage
from pages.login_page import LoginPage
from pages.register_page import RegisterPage
from utils.data_builders import UserBuilder

pytestmark = pytest.mark.ui


@pytest.mark.e2e
def test_register_then_login(page, track_user):
    new_user = UserBuilder().build()
    track_user(new_user.email)

    RegisterPage(page).open().register(new_user)
    expect(page).to_have_url(re.compile(r"/auth/login$"))

    LoginPage(page).login(new_user.email, new_user.password)
    AccountPage(page).expect_logged_in(new_user.first_name)


def test_register_form_requires_mandatory_fields(page):
    register = RegisterPage(page).open()
    register.submit.click()

    expect(page.get_by_test_id("first-name-error")).to_be_visible()
    expect(page.get_by_test_id("email-error")).to_be_visible()
    expect(page.get_by_test_id("password-error")).to_be_visible()


def test_register_with_existing_email_is_rejected(page, user):
    duplicate = UserBuilder().with_(email=user.email).build()

    RegisterPage(page).open().register(duplicate)

    expect(page.get_by_test_id("register-error")).to_contain_text("already exists")
