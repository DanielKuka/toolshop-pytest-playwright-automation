"""Thin, typed wrapper over `requests` for the Toolshop REST API."""
import logging

import requests

from config.settings import settings

log = logging.getLogger("api")


class ApiClient:
    def __init__(self, base_url: str = settings.api_base_url, timeout: float = settings.api_timeout):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    # ---- low level -------------------------------------------------------
    def request(self, method: str, path: str, token: str | None = None, **kwargs) -> requests.Response:
        headers = kwargs.pop("headers", {})
        if token:
            headers["Authorization"] = f"Bearer {token}"
        url = f"{self.base_url}{path}"
        response = self.session.request(method, url, headers=headers, timeout=self.timeout, **kwargs)
        log.info("%s %s -> %s (%.0f ms)", method, url, response.status_code, response.elapsed.total_seconds() * 1000)
        return response

    # ---- products / catalog ---------------------------------------------
    def get_products(self, **params) -> requests.Response:
        return self.request("GET", "/products", params=params)

    def get_product(self, product_id: str) -> requests.Response:
        return self.request("GET", f"/products/{product_id}")

    def search_products(self, query: str) -> requests.Response:
        return self.request("GET", "/products/search", params={"q": query})

    def get_brands(self) -> requests.Response:
        return self.request("GET", "/brands")

    def get_categories(self) -> requests.Response:
        return self.request("GET", "/categories")

    # ---- users / auth -----------------------------------------------------
    def register_user(self, payload: dict) -> requests.Response:
        return self.request("POST", "/users/register", json=payload)

    def login(self, email: str, password: str) -> requests.Response:
        return self.request("POST", "/users/login", json={"email": email, "password": password})

    def me(self, token: str | None) -> requests.Response:
        return self.request("GET", "/users/me", token=token)

    # ---- admin (test-data cleanup) -------------------------------------
    def admin_find_users(self, admin_token: str, email: str) -> requests.Response:
        return self.request("GET", "/users/search", token=admin_token, params={"q": email})

    def admin_delete_user(self, admin_token: str, user_id: str) -> requests.Response:
        return self.request("DELETE", f"/users/{user_id}", token=admin_token)

    # ---- carts -------------------------------------------------------------
    def create_cart(self) -> requests.Response:
        return self.request("POST", "/carts")

    def add_to_cart(self, cart_id: str, product_id: str, quantity: int = 1) -> requests.Response:
        return self.request("POST", f"/carts/{cart_id}", json={"product_id": product_id, "quantity": quantity})

    def get_cart(self, cart_id: str) -> requests.Response:
        return self.request("GET", f"/carts/{cart_id}")
