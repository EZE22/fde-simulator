"""Tests for the list of people who are allowed in."""

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.invites import add_invite, find_invite

INSERT = text(
    "INSERT INTO invites (id, email, role) VALUES (gen_random_uuid(), :email, :role)"
)


def test_invited_person_is_found(engine: Engine) -> None:
    with Session(engine) as session:
        assert add_invite(session, "ana@example.com", "student")

    with Session(engine) as session:
        invite = find_invite(session, "ana@example.com")

    assert invite is not None
    assert invite.role == "student"
    assert invite.invited_at.tzinfo is not None


def test_uninvited_person_is_not_found(engine: Engine) -> None:
    with Session(engine) as session:
        assert find_invite(session, "stranger@example.com") is None


def test_letter_case_does_not_matter(engine: Engine) -> None:
    """People type their email in different ways, but they are one person."""
    with Session(engine) as session:
        assert add_invite(session, "Ben@Example.com", "student")
        assert not add_invite(session, "ben@example.com", "student")

        assert find_invite(session, "BEN@EXAMPLE.COM") is not None


def test_second_invite_does_not_change_the_role(engine: Engine) -> None:
    with Session(engine) as session:
        add_invite(session, "cara@example.com", "student")
        add_invite(session, "cara@example.com", "trainer")

        invite = find_invite(session, "cara@example.com")

    assert invite is not None
    assert invite.role == "student"


@pytest.mark.parametrize(
    ("email", "role"),
    [
        ("dan@example.com", "trainer"),
        ("Dan@example.com", "student"),
        ("eve@example.com", "admin"),
    ],
    ids=["duplicate", "capital letter", "unknown role"],
)
def test_database_rejects_bad_rows(engine: Engine, email: str, role: str) -> None:
    """This skips our code on purpose, to test the database's own rules."""
    with Session(engine) as session:
        add_invite(session, "dan@example.com", "student")

        with pytest.raises(IntegrityError) as caught:
            session.execute(INSERT, {"email": email, "role": role})

    # Errors go to the logs, and full emails must not.
    assert "example.com" not in str(caught.value)
    assert "example.com" not in str(caught.value.__cause__)
