"""Tests for updating the database before the app starts."""

import logging
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, inspect, text
from sqlalchemy.orm import Session

from app.database import Base
from app.invites import find_invite
from app.migrate import add_first_trainer, main, update_database
from app.scenario_file import ScenarioFileError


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


def test_start_fills_an_empty_database(
    engine: Engine, alembic_config: Config, caplog: pytest.LogCaptureFixture
) -> None:
    """The log says how many facts there are, but never what they say."""
    caplog.set_level(logging.INFO)
    command.downgrade(alembic_config, "base")

    main()

    with engine.connect() as connection:
        customer = connection.scalar(text("SELECT customer_name FROM brief"))
        facts = connection.scalars(text("SELECT text FROM facts")).all()
    assert customer == "Sam Rivera"
    assert len(facts) == 3
    assert "3 facts" in caplog.text
    assert not any(fact in caplog.text for fact in facts)


def test_bad_scenario_file_stops_the_start(
    engine: Engine,
    alembic_config: Config,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """The file is checked first, so a mistake can't leave things half done."""
    command.downgrade(alembic_config, "base")
    monkeypatch.setenv("SCENARIO_FILE", str(tmp_path / "nothing.json"))

    with pytest.raises(ScenarioFileError):
        main()

    assert not inspect(engine).has_table("brief")
