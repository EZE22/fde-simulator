"""Connect to the database."""

from collections.abc import Iterator

import psycopg
from fastapi import Request
from sqlalchemy import Engine, ExceptionContext, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session

from app.config import Settings


class Base(DeclarativeBase):
    """The parent of every table class."""


def create_database_engine(settings: Settings) -> Engine:
    """Create the pool of connections that the whole app shares."""
    engine = create_engine(
        str(settings.database_url.get_secret_value()),
        # Render can restart the database, which leaves dead connections behind.
        pool_pre_ping=True,
        # Errors go to the logs, and they must not show what a student wrote.
        hide_parameters=True,
    )
    event.listen(engine, "handle_error", hide_row)
    return engine


def get_session(request: Request) -> Iterator[Session]:
    """Give one request its own session, and close it afterwards."""
    with Session(request.app.state.engine) as session:
        yield session


def hide_row(context: ExceptionContext) -> None:
    """Remove the rejected row, which PostgreSQL adds to its error messages."""
    error = context.original_exception
    if isinstance(error, psycopg.Error) and error.diag.message_primary:
        error.args = (error.diag.message_primary,)
        if context.sqlalchemy_exception:
            context.sqlalchemy_exception.args = error.args
