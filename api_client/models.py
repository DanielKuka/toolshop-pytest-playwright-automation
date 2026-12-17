"""Pydantic models used as response contracts: a schema drift fails the test loudly."""
from pydantic import BaseModel, ConfigDict


class _Model(BaseModel):
    model_config = ConfigDict(extra="ignore")


class Brand(_Model):
    id: str
    name: str
    slug: str | None = None  # absent when the brand is embedded in a product


class Category(_Model):
    id: str
    name: str
    slug: str
    parent_id: str | None = None


class Product(_Model):
    id: str
    name: str
    description: str
    price: float
    in_stock: bool
    is_rental: bool
    is_eco_friendly: bool
    brand: Brand
    category: Category


class ProductPage(_Model):
    current_page: int
    data: list[Product]
    per_page: int
    total: int
    last_page: int


class Address(_Model):
    street: str
    city: str
    state: str | None = None
    country: str
    postal_code: str | None = None


class User(_Model):
    id: str
    first_name: str
    last_name: str
    email: str
    phone: str | None = None
    address: Address


class TokenResponse(_Model):
    access_token: str
    token_type: str
    expires_in: int
