"""Tests for the tables that hold the brief and the hidden facts."""

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import DataError, IntegrityError
from sqlalchemy.orm import Session

from app.scenario import save_scenario
from app.scenario_file import BriefText, FactText, Scenario

BRIEF = text(
    "INSERT INTO brief "
    "(id, customer_name, job_title, company, about_business, request) "
    "VALUES (:id, 'Sam', 'Owner', 'Sam''s Bikes', 'We fix bikes.', 'I want an app.')"
)
FACT = text("INSERT INTO facts (key, text) VALUES (:key, :text)")


@pytest.mark.parametrize("second_id", [1, 2])
def test_second_brief_is_refused(engine: Engine, second_id: int) -> None:
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM brief"))
        connection.execute(BRIEF, {"id": 1})

        with pytest.raises(IntegrityError):
            connection.execute(BRIEF, {"id": second_id})


@pytest.mark.parametrize("key", ["fact-01", "Fact-02", "the big secret", ""])
def test_bad_fact_key_is_refused(engine: Engine, key: str) -> None:
    """The first key is fine, but it's already taken."""
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM facts"))
        connection.execute(FACT, {"key": "fact-01", "text": "made-up secret"})

        with pytest.raises(IntegrityError) as caught:
            connection.execute(FACT, {"key": key, "text": "made-up secret"})

    # Errors go to the logs, and hidden facts must not.
    assert "made-up secret" not in str(caught.value)
    assert "made-up secret" not in str(caught.value.__cause__)


def make_scenario(request: str, facts: dict[str, str]) -> Scenario:
    """Make a scenario like the ones that come from the file."""
    brief = BriefText(
        customer_name="Ana",
        job_title="Owner",
        company="Ana's Cafe",
        about_business="We sell coffee.",
        request=request,
    )
    return Scenario(
        brief=brief,
        facts=[FactText(key=key, text=fact) for key, fact in facts.items()],
    )


def save(engine: Engine, scenario: Scenario) -> None:
    """Save a scenario the way each start does."""
    with Session(engine) as session:
        save_scenario(session, scenario)


def read_tables(engine: Engine) -> tuple[list[str], dict[str, str]]:
    """Read every request and fact straight from the database."""
    with engine.connect() as connection:
        requests = connection.scalars(text("SELECT request FROM brief")).all()
        facts = connection.execute(text("SELECT key, text FROM facts")).all()
    return list(requests), {row[0]: row[1] for row in facts}


def test_saving_twice_makes_no_duplicates(engine: Engine) -> None:
    """This runs at every start."""
    scenario = make_scenario("A website", {"fact-01": "one", "fact-02": "two"})

    save(engine, scenario)
    save(engine, scenario)

    assert read_tables(engine) == (["A website"], {"fact-01": "one", "fact-02": "two"})


def test_changed_file_updates_the_tables(engine: Engine) -> None:
    """The file is the only source, so the tables must match it exactly."""
    save(engine, make_scenario("A website", {"fact-01": "one", "fact-02": "two"}))

    save(engine, make_scenario("An app", {"fact-02": "new", "fact-03": "three"}))

    assert read_tables(engine) == (["An app"], {"fact-02": "new", "fact-03": "three"})


def test_failed_save_changes_nothing_and_hides_the_text(engine: Engine) -> None:
    """PostgreSQL can't store the character \\x00, so the second save fails."""
    save(engine, make_scenario("A website", {"fact-01": "one"}))

    with pytest.raises(DataError) as caught:
        save(engine, make_scenario("An app", {"fact-01": "made-up secret\x00"}))

    assert read_tables(engine) == (["A website"], {"fact-01": "one"})
    assert "made-up secret" not in str(caught.value)
    assert "made-up secret" not in str(caught.value.__cause__)
