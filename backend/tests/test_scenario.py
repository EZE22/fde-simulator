"""Tests for the tables that hold the brief and the hidden facts."""

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import IntegrityError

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
