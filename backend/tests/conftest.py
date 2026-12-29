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


@pytest.fixture(autouse=True)
def database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    """Give every test a database address, because the app needs one to start."""
    monkeypatch.setenv("DATABASE_URL", f"{SERVER}/fde_test")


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
        command.upgrade(alembic_config, "head")
        test_engine = create_database_engine(load_settings())
    yield test_engine
    test_engine.dispose()
