"""Add the brief and the facts. This repo is public, so add no scenario text."""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"


def upgrade() -> None:
    """Make the change."""
    op.create_table(
        "brief",
        sa.Column("id", sa.Integer(), autoincrement=False, nullable=False),
        sa.Column("customer_name", sa.String(length=100), nullable=False),
        sa.Column("job_title", sa.String(length=100), nullable=False),
        sa.Column("company", sa.String(length=100), nullable=False),
        sa.Column("about_business", sa.Text(), nullable=False),
        sa.Column("request", sa.Text(), nullable=False),
        sa.CheckConstraint("id = 1", name="brief_is_the_only_one"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "facts",
        sa.Column("key", sa.String(length=20), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.CheckConstraint("key ~ '^fact-[0-9]{2}$'", name="facts_key_is_plain"),
        sa.PrimaryKeyConstraint("key"),
    )


def downgrade() -> None:
    """Undo the change."""
    op.drop_table("facts")
    op.drop_table("brief")
