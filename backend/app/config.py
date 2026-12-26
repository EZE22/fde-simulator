"""Load settings from environment variables and check them."""

from pydantic_settings import BaseSettings


class SettingsError(Exception):
    """A setting is missing or not allowed."""


class Settings(BaseSettings):
    """Every setting the back end needs."""


def load_settings() -> Settings:
    """Read the settings, or explain which ones are wrong."""
    raise NotImplementedError
