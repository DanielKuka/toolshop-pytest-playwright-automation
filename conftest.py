"""Shared fixtures. API fixtures are used both by API tests and to set up data for UI tests."""
import logging
import re

import pytest
from playwright.sync_api import BrowserContext, Page

from api_client.client import ApiClient
from config.settings import settings
from utils.data_builders import TEST_EMAIL_PATTERN, UserBuilder, UserData

log = logging.getLogger("cleanup")


# --------------------------------------------------------------------------- config
@pytest.fixture(scope="session", autouse=True)
def _use_data_test_attribute(playwright):
    """The app exposes `data-test` ids -> page.get_by_test_id() will use them."""
    playwright.selectors.set_test_id_attribute("data-test")


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "base_url": settings.ui_base_url,
        "viewport": {"width": 1440, "height": 900},
        "locale": "en-US",
    }


# --------------------------------------------------------------------------- API
@pytest.fixture(scope="session")
def api() -> ApiClient:
    return ApiClient()


@pytest.fixture(scope="session")
def created_emails(api: ApiClient):
    """Registry of users created by tests. Everything registered here is deleted at the end of the
    session (per xdist worker) through the admin API - whether the tests passed or failed."""
    emails: set[str] = set()
    yield emails

    if not emails:
        return
    if not (settings.admin_email and settings.admin_password):
        log.warning("ADMIN_EMAIL/ADMIN_PASSWORD not set - %d test users were left behind", len(emails))
        return
    login = api.login(settings.admin_email, settings.admin_password)
    if login.status_code != 200:
        log.warning("Admin login failed (%s) - %d test users were left behind", login.status_code, len(emails))
        return
    admin_token = login.json()["access_token"]
    for email in emails:
        if not re.match(TEST_EMAIL_PATTERN, email):   # safety net: never touch foreign accounts
            continue
        for found in api.admin_find_users(admin_token, email).json().get("data", []):
            if found["email"] == email:
                api.admin_delete_user(admin_token, found["id"])


@pytest.fixture
def track_user(created_emails):
    """Call `track_user(email)` in tests that create a user themselves (e.g. via the UI form)."""
    return created_emails.add


@pytest.fixture
def user(api: ApiClient, track_user) -> UserData:
    """A fresh, registered user (created through the API - fast and isolated per test)."""
    data = UserBuilder().build()
    track_user(data.email)
    response = api.register_user(data.to_api_payload())
    assert response.status_code == 201, response.text
    return data


@pytest.fixture
def token(api: ApiClient, user: UserData) -> str:
    response = api.login(user.email, user.password)
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


@pytest.fixture(scope="session")
def any_product(api: ApiClient) -> dict:
    """First in-stock product from the catalog, used as stable input for cart tests."""
    products = api.get_products().json()["data"]
    return next(p for p in products if p["in_stock"])


# --------------------------------------------------------------------------- UI
@pytest.fixture
def auth_page(context: BrowserContext, token: str) -> Page:
    """Page that is already logged in: token is injected before the app boots (no UI login)."""
    # Seed the token only once per tab: init scripts run on every document load,
    # which would silently "log the user back in" after a logout/reload.
    context.add_init_script(
        "if (!sessionStorage.getItem('qa-seeded')) {"
        f" localStorage.setItem('auth-token', '{token}'); sessionStorage.setItem('qa-seeded', '1'); }}"
    )
    return context.new_page()
