"""Keep the customer's brief, and the facts that students have to discover."""

from sqlalchemy import CheckConstraint, String, Text, delete
from sqlalchemy.orm import Mapped, Session, mapped_column

from app.database import Base
from app.scenario_file import Scenario


class Brief(Base):
    """What every student may read about the customer."""

    __tablename__ = "brief"
    # Release 1 has one customer, so a second brief would be a mistake.
    __table_args__ = (CheckConstraint("id = 1", name="brief_is_the_only_one"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False, default=1)
    customer_name: Mapped[str] = mapped_column(String(100))
    job_title: Mapped[str] = mapped_column(String(100))
    company: Mapped[str] = mapped_column(String(100))
    about_business: Mapped[str] = mapped_column(Text)
    request: Mapped[str] = mapped_column(Text)


class Fact(Base):
    """One hidden fact. Students may only see the ones they have earned."""

    __tablename__ = "facts"
    # Keys can end up in logs, so they must be too plain to give a fact away.
    __table_args__ = (
        CheckConstraint("key ~ '^fact-[0-9]{2}$'", name="facts_key_is_plain"),
    )

    key: Mapped[str] = mapped_column(String(20), primary_key=True)
    text: Mapped[str] = mapped_column(Text)


def save_scenario(session: Session, scenario: Scenario) -> None:
    """Make both tables match the file, or change nothing if that fails."""
    session.merge(Brief(id=1, **scenario.brief.model_dump()))
    for fact in scenario.facts:
        session.merge(Fact(key=fact.key, text=fact.text))
    keys = [fact.key for fact in scenario.facts]
    session.execute(delete(Fact).where(Fact.key.not_in(keys)))
    session.commit()
