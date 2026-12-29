"""Tell Alembic which database to change and which tables we want."""

import logging

from alembic import context

from app.config import load_settings
from app.database import create_database_engine
from app.projects import Project

# Shows each migration as it runs, so a deploy log proves what changed.
logging.basicConfig(level=logging.INFO)

with create_database_engine(load_settings()).connect() as connection:
    context.configure(connection=connection, target_metadata=Project.metadata)
    with context.begin_transaction():
        context.run_migrations()
