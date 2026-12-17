"""Central place for environment configuration (12-factor style)."""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    ui_base_url: str = os.getenv("UI_BASE_URL", "https://practicesoftwaretesting.com")
    api_base_url: str = os.getenv("API_BASE_URL", "https://api.practicesoftwaretesting.com")
    api_timeout: float = float(os.getenv("API_TIMEOUT", "20"))
    # Admin credentials are only used to delete the users the tests created (teardown).
    admin_email: str | None = os.getenv("ADMIN_EMAIL")
    admin_password: str | None = os.getenv("ADMIN_PASSWORD")


settings = Settings()
