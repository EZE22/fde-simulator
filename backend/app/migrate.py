"""Update the database before the app starts."""

import logging
from pathlib import Path

from alembic import command
from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy.orm import Session

from app.config import load_settings
from app.database import create_database_engine
from app.invites import add_invite

logger = logging.getLogger(__name__)


def update_database() -> None:
    """Run the migrations that this version of the app has."""
    config = Config(toml_file=Path(__file__).parent.parent / "pyproject.toml")
    known = {
        script.revision
        for script in ScriptDirectory.from_config(config).walk_revisions()
    }
    with create_database_engine(load_settings()).connect() as connection:
        current = MigrationContext.configure(connection).get_current_revision()

    # After a rollback, the database is newer than the code. Migrations only add
    # things, so the older code still works, and stopping would block the rollback.
    if current is not None and current not in known:
        logger.warning("Database is on a newer migration, %s. Leaving it.", current)
        return
    command.upgrade(config, "head")


def add_first_trainer() -> None:
    """Invite the person who invites everyone else."""
    settings = load_settings()
    with Session(create_database_engine(settings)) as session:
        add_invite(session, settings.first_trainer_email.get_secret_value(), "trainer")


def main() -> None:
    """Get the database ready for this version of the app."""


if __name__ == "__main__":
    update_database()
    add_first_trainer()
