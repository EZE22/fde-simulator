"""Load settings from environment variables and check them."""

from typing import Literal

from pydantic import ValidationError
from pydantic_settings import BaseSettings


class SettingsError(Exception):
    """A setting is missing or not allowed."""


class Settings(BaseSettings):
    """Every setting the back end needs."""

    environment: Literal["development", "test", "production"]


def load_settings() -> Settings:
    """Read the settings, or explain which ones are wrong."""
    try:
        return Settings()
    except ValidationError as error:
        names = ", ".join(str(item["loc"][0]).upper() for item in error.errors())
        # "from None" drops the original error, which would print the bad value.
        raise SettingsError(
            f"Missing or invalid settings: {names}. See .env.example."
        ) from None
