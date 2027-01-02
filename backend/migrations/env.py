"""Tell Alembic which database to change and which tables we want."""

import logging

from alembic import context

# Alembic only sees a table after its class is imported.
import app.invites
import app.projects
import app.scenario  # noqa: F401
from app.config import load_settings
from app.database import Base, create_database_engine

# Shows each migration as it runs, so a deploy log proves what changed.
logging.basicConfig(level=logging.INFO)

with create_database_engine(load_settings()).connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
