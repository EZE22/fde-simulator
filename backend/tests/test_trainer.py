"""Tests for the endpoints that manage the invite list."""

from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, delete
from sqlalchemy.orm import Session

from app.invites import Invite, add_invite, find_invite
from app.main import create_app
from app.sign_in import read_email

STUDENT = "list-student@example.com"
TRAINER = "list-trainer@example.com"
NEW = "list-new@example.com"


@pytest.fixture
def app(engine: Engine, monkeypatch: pytest.MonkeyPatch) -> FastAPI:
    """Start with one student and one trainer on the list."""
    monkeypatch.setenv("ENVIRONMENT", "test")
    with Session(engine) as session:
        session.execute(delete(Invite))
        add_invite(session, STUDENT, "student")
        add_invite(session, TRAINER, "trainer")
    return create_app()


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    """Start the app, so its settings and database are ready."""
    with TestClient(app) as client:
        yield client


@pytest.fixture
def trainer(app: FastAPI, client: TestClient) -> TestClient:
    """Sign in as the trainer. The token checks have their own tests."""
    app.dependency_overrides[read_email] = lambda: TRAINER
    return client


def find_person(engine: Engine, email: str) -> Invite | None:
    """Look in the database itself, not at what the endpoint says."""
    with Session(engine) as session:
        return find_invite(session, email)


def address_of(engine: Engine, email: str) -> str:
    """Build the address for removing someone."""
    person = find_person(engine, email)
    assert person is not None
    return f"/api/invites/{person.id}"


def test_trainer_sees_everyone(trainer: TestClient) -> None:
    people = trainer.get("/api/invites").json()

    assert [(person["email"], person["role"]) for person in people] == [
        (STUDENT, "student"),
        (TRAINER, "trainer"),
    ]
    assert all(person["invited_at"] for person in people)


def test_trainer_adds_someone(trainer: TestClient, engine: Engine) -> None:
    body = {"email": NEW.upper(), "role": "student"}

    assert trainer.post("/api/invites", json=body).status_code == 204

    person = find_person(engine, NEW)
    assert person is not None
    assert person.role == "student"


def test_adding_someone_twice_keeps_their_role(
    trainer: TestClient, engine: Engine
) -> None:
    body = {"email": STUDENT, "role": "trainer"}

    assert trainer.post("/api/invites", json=body).status_code == 409

    person = find_person(engine, STUDENT)
    assert person is not None
    assert person.role == "student"


@pytest.mark.parametrize(
    "body",
    [{"email": "typo", "role": "student"}, {"email": NEW, "role": "admin"}],
    ids=["bad email", "unknown role"],
)
def test_bad_invite_is_refused(trainer: TestClient, body: dict[str, str]) -> None:
    assert trainer.post("/api/invites", json=body).status_code == 422


def test_trainer_removes_someone(trainer: TestClient, engine: Engine) -> None:
    """Doing it twice is fine, because two trainers might both click."""
    address = address_of(engine, STUDENT)

    assert trainer.delete(address).status_code == 204
    assert trainer.delete(address).status_code == 204

    assert find_person(engine, STUDENT) is None


def test_trainer_cannot_remove_themselves(trainer: TestClient, engine: Engine) -> None:
    assert trainer.delete(address_of(engine, TRAINER)).status_code == 409

    assert find_person(engine, TRAINER) is not None


@pytest.mark.parametrize(
    ("email", "status"),
    [(None, 401), ("list-stranger@example.com", 403), (STUDENT, 403)],
    ids=["nobody", "stranger", "student"],
)
def test_only_trainers_can_use_the_list(
    app: FastAPI, client: TestClient, engine: Engine, email: str | None, status: int
) -> None:
    """Hiding the page isn't security, so every endpoint must refuse."""
    if email:
        app.dependency_overrides[read_email] = lambda: email
    new_trainer = {"email": NEW, "role": "trainer"}

    assert client.get("/api/invites").status_code == status
    assert client.post("/api/invites", json=new_trainer).status_code == status
    assert client.delete(address_of(engine, TRAINER)).status_code == status

    assert find_person(engine, NEW) is None
    assert find_person(engine, TRAINER) is not None
