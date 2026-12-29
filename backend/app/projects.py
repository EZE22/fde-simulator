"""Save and read projects."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, Session, mapped_column

from app.database import Base


class Project(Base):
    """One student's work on one customer problem."""

    __tablename__ = "projects"

    # Random, because this will be in web addresses and 1, 2, 3 is easy to guess.
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


def save_project(session: Session, name: str) -> Project:
    """Save a new project."""
    project = Project(name=name)
    session.add(project)
    session.commit()
    return project


def get_project(session: Session, project_id: UUID) -> Project | None:
    """Find a project, or return None if there isn't one."""
    return session.get(Project, project_id)
