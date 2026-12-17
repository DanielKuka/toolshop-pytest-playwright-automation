"""Test-data builders: unique, valid-by-default payloads that tests tweak via overrides."""
import uuid
from dataclasses import asdict, dataclass, field

from faker import Faker

fake = Faker()

DEFAULT_PASSWORD = "Str0ng!Pass#2026"
TEST_EMAIL_PATTERN = r"^qa\.[0-9a-f]{12}@example\.com$"   # only users matching this may ever be deleted


@dataclass
class UserData:
    first_name: str = field(default_factory=fake.first_name)
    last_name: str = field(default_factory=fake.last_name)
    email: str = field(default_factory=lambda: f"qa.{uuid.uuid4().hex[:12]}@example.com")
    password: str = DEFAULT_PASSWORD
    phone: str = "0501234567"
    dob: str = "1990-01-01"
    street: str = "1 Khreshchatyk St"
    house_number: str = "1"
    city: str = "Kyiv"
    state: str = "Kyiv"
    country: str = "UA"
    postal_code: str = "01001"

    def to_api_payload(self) -> dict:
        data = asdict(self)
        address = {k: data.pop(k) for k in ("street", "house_number", "city", "state", "country", "postal_code")}
        return {**data, "address": address}


class UserBuilder:
    """Fluent builder:  UserBuilder().with_(password='weak').build()"""

    def __init__(self) -> None:
        self._user = UserData()

    def with_(self, **overrides) -> "UserBuilder":
        for key, value in overrides.items():
            if not hasattr(self._user, key):
                raise AttributeError(f"UserData has no field '{key}'")
            setattr(self._user, key, value)
        return self

    def build(self) -> UserData:
        return self._user
