"""Keep the list of people who are allowed in."""

from datetime import datetime
from typing import Literal
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, String, delete, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Mapped, Session, mapped_column

from app.database import Base

Role = Literal["student", "trainer"]


class Invite(Base):
    """One person who may sign in, and what they may do."""

    __tablename__ = "invites"
    # The database checks these too, in case our own code has a mistake.
    __table_args__ = (
        CheckConstraint("email = lower(email)", name="invites_email_is_lower_case"),
        CheckConstraint("role IN ('student', 'trainer')", name="invites_role_is_known"),
    )

    # Web addresses use this instead of the email, because they end up in logs.
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    role: Mapped[Role] = mapped_column(String(20))
    invited_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


def add_invite(session: Session, email: str, role: Role) -> bool:
    """Invite a person, and return False if they were already on the list."""
    # One step, so two people adding the same email can't both succeed.
    statement = (
        insert(Invite)
        .values(email=email.lower(), role=role)
        .on_conflict_do_nothing(index_elements=[Invite.email])
        .returning(Invite.id)
    )
    added = session.scalar(statement) is not None
    session.commit()
    return added


def find_invite(session: Session, email: str) -> Invite | None:
    """Find a person by email, or return None if they aren't invited."""
    return session.scalar(select(Invite).where(Invite.email == email.lower()))


def list_invites(session: Session) -> list[Invite]:
    """List everyone who is invited, in alphabetical order."""
    return list(session.scalars(select(Invite).order_by(Invite.email)))


def remove_invite(session: Session, invite_id: UUID) -> None:
    """Remove a person. If they are already gone, nothing happens."""
    session.execute(delete(Invite).where(Invite.id == invite_id))
    session.commit()
