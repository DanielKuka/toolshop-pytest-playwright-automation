import re

import pytest
from playwright.sync_api import expect

from pages.account_page import AccountPage
from pages.login_page import LoginPage

pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_login_with_valid_credentials(page, user):
    LoginPage(page).open().login(user.email, user.password)

    AccountPage(page).expect_logged_in(user.first_name)


def test_login_with_wrong_password_shows_error(page, user):
    login = LoginPage(page).open().login(user.email, "Wrong!Pass#1")

    expect(login.error).to_have_text("Invalid email or password")
    expect(page).to_have_url(re.compile(r"/auth/login$"))


def test_login_with_empty_form_shows_validation(page):
    login = LoginPage(page).open()
    login.submit.click()

    expect(login.email_error).to_be_visible()
    expect(login.password_error).to_be_visible()


def test_protected_page_redirects_anonymous_user(page):
    page.goto("/account")

    expect(page).to_have_url(re.compile(r"/auth/login$"))


def test_logout(auth_page):
    auth_page.goto("/account")
    AccountPage(auth_page).expect_logged_in()

    auth_page.get_by_test_id("nav-menu").click()
    auth_page.get_by_test_id("nav-sign-out").click()

    expect(auth_page).to_have_url(re.compile(r"/auth/login$"))
    expect(auth_page.get_by_test_id("nav-sign-in")).to_be_visible()
