"""Tests for saving and reading projects."""

from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine
from sqlalchemy.exc import DataError
from sqlalchemy.orm import Session

from app.projects import get_project, save_project


def test_saved_project_can_be_read_back(engine: Engine) -> None:
    """A second session proves it came from the database, not from memory."""
    with Session(engine) as session:
        project_id = save_project(session, "Furniture store chatbot").id

    with Session(engine) as session:
        project = get_project(session, project_id)

    assert project is not None
    assert project.name == "Furniture store chatbot"
    assert project.created_at.tzinfo is not None


def test_unknown_project_is_not_found(engine: Engine) -> None:
    """An old or mistyped link must not crash the app."""
    with Session(engine) as session:
        assert get_project(session, uuid4()) is None


def test_database_error_hides_what_was_saved(engine: Engine) -> None:
    """Errors go to the logs, and student text must not."""
    with Session(engine) as session, pytest.raises(DataError) as caught:
        save_project(session, "private words " * 10)

    assert "private words" not in str(caught.value)


@pytest.mark.usefixtures("engine")
def test_migrations_match_the_tables(
    alembic_config: Config, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Fails if someone changes a table class but forgets the migration."""
    monkeypatch.setenv("ENVIRONMENT", "test")

    command.check(alembic_config)
