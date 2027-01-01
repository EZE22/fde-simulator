"""Load settings from environment variables and check them."""

from pathlib import Path
from typing import Annotated, Literal

from pydantic import PostgresDsn, Secret, StringConstraints, ValidationError
from pydantic_settings import BaseSettings

from app.emails import Email


class SettingsError(Exception):
    """A setting is missing or not allowed."""


class Settings(BaseSettings):
    """Every setting the back end needs."""

    environment: Literal["development", "test", "production"]
    # Secret keeps the password hidden if the settings are ever printed.
    database_url: Secret[PostgresDsn]
    # Secret here too, because the logs must not show a real email.
    first_trainer_email: Secret[Email]
    # Tokens made for any other Firebase project are refused.
    firebase_project_id: Annotated[str, StringConstraints(min_length=1)]
    # Only the path. The file is private, so nothing in it belongs in the settings.
    scenario_file: Path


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
