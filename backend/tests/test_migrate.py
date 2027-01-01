"""Tests for updating the database before the app starts."""

from collections.abc import Iterator

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, inspect, text
from sqlalchemy.orm import Session

from app.database import Base
from app.invites import find_invite
from app.migrate import add_first_trainer, update_database


@pytest.fixture(autouse=True)
def clean_up(
    engine: Engine, alembic_config: Config, monkeypatch: pytest.MonkeyPatch
) -> Iterator[None]:
    """Rebuild the tables, so the other tests don't depend on these ones."""
    monkeypatch.setenv("ENVIRONMENT", "test")
    yield
    command.stamp(alembic_config, "base", purge=True)
    Base.metadata.drop_all(engine)
    command.upgrade(alembic_config, "head")


def test_empty_database_gets_its_tables(engine: Engine, alembic_config: Config) -> None:
    """The first deploy starts with a database that has nothing in it."""
    command.downgrade(alembic_config, "base")

    update_database()

    assert inspect(engine).has_table("projects")


@pytest.mark.parametrize("table", ["brief", "facts"])
def test_migrations_add_no_scenario_text(
    engine: Engine, alembic_config: Config, table: str
) -> None:
    """Migrations are public, so only the private file may hold the scenario."""
    command.downgrade(alembic_config, "base")

    update_database()

    with engine.connect() as connection:
        rows = connection.scalar(text(f"SELECT count(*) FROM {table}"))
    assert rows == 0


def test_older_app_starts_with_a_newer_database(
    engine: Engine, caplog: pytest.LogCaptureFixture
) -> None:
    """A rollback brings back old code, but the database stays new."""
    with engine.begin() as connection:
        connection.execute(text("UPDATE alembic_version SET version_num = '9999'"))

    update_database()

    assert "9999" in caplog.text


def test_first_trainer_is_added_once(engine: Engine) -> None:
    """This runs at every start, so running it again must change nothing."""
    add_first_trainer()
    add_first_trainer()

    with Session(engine) as session:
        invite = find_invite(session, "trainer@example.com")

    assert invite is not None
    assert invite.role == "trainer"
