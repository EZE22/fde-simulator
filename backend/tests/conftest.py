"""Setup that every test shares."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, create_engine, text

from app.config import load_settings
from app.database import create_database_engine

SERVER = "postgresql://postgres:postgres@127.0.0.1:5432"
TRAINER = "trainer@example.com"
SAMPLE = Path(__file__).parent.parent / "sample_scenario.json"


@pytest.fixture(autouse=True)
def required_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    """Give every test the settings that the app needs to start."""
    monkeypatch.setenv("DATABASE_URL", f"{SERVER}/fde_test")
    monkeypatch.setenv("FIRST_TRAINER_EMAIL", TRAINER)
    monkeypatch.setenv("FIREBASE_PROJECT_ID", "fde-test")
    monkeypatch.setenv("SCENARIO_FILE", str(SAMPLE))


@pytest.fixture(scope="session")
def alembic_config() -> Config:
    """Read the same migration settings as the command line."""
    return Config(toml_file=Path(__file__).parent.parent / "pyproject.toml")


@pytest.fixture(scope="session")
def engine(alembic_config: Config) -> Iterator[Engine]:
    """Start each run with an empty test database, built by the migrations."""
    server = create_engine(f"{SERVER}/postgres", isolation_level="AUTOCOMMIT")
    with server.connect() as connection:
        connection.execute(text("DROP DATABASE IF EXISTS fde_test WITH (FORCE)"))
        connection.execute(text("CREATE DATABASE fde_test"))

    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("ENVIRONMENT", "test")
        patch.setenv("DATABASE_URL", f"{SERVER}/fde_test")
        patch.setenv("FIRST_TRAINER_EMAIL", TRAINER)
        patch.setenv("FIREBASE_PROJECT_ID", "fde-test")
        patch.setenv("SCENARIO_FILE", str(SAMPLE))
        command.upgrade(alembic_config, "head")
        test_engine = create_database_engine(load_settings())
    yield test_engine
    test_engine.dispose()
