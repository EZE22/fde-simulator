"""Connect to the database."""

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import Settings


class Base(DeclarativeBase):
    """The parent of every table class."""


def create_database_engine(settings: Settings) -> Engine:
    """Create the pool of connections that the whole app shares."""
    return create_engine(
        str(settings.database_url.get_secret_value()),
        # Render can restart the database, which leaves dead connections behind.
        pool_pre_ping=True,
        # Errors go to the logs, and they must not show what a student wrote.
        hide_parameters=True,
    )
