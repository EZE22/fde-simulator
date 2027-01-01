"""Tests for the endpoint that sends the customer's brief."""

import logging
from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, delete, event
from sqlalchemy.orm import Session

from app.invites import add_invite
from app.main import create_app
from app.scenario import Brief, save_scenario
from app.scenario_file import Scenario
from app.sign_in import read_email

STUDENT = "brief-student@example.com"
BRIEF = {
    "customer_name": "Ana Lopez",
    "job_title": "Owner",
    "company": "Ana's Cafe",
    "about_business": "We sell coffee.",
    "request": "I want a website.",
}
FACTS = ["The oven is broken.", "The lease ends in May."]


@pytest.fixture
def app(engine: Engine, monkeypatch: pytest.MonkeyPatch) -> FastAPI:
    """Start with one invited student, a brief, and two hidden facts."""
    monkeypatch.setenv("ENVIRONMENT", "test")
    facts = [
        {"key": f"fact-{number:02}", "text": fact}
        for number, fact in enumerate(FACTS, start=1)
    ]
    scenario = Scenario.model_validate({"brief": BRIEF, "facts": facts})
    with Session(engine) as session:
        add_invite(session, STUDENT, "student")
        save_scenario(session, scenario)
    return create_app()


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    """Start the app, and get a 500 answer for a crash, like a browser does."""
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client


@pytest.fixture
def student(app: FastAPI, client: TestClient) -> TestClient:
    """Sign in as the student. The token checks have their own tests."""
    app.dependency_overrides[read_email] = lambda: STUDENT
    return client


def test_missing_token_is_refused(client: TestClient) -> None:
    assert client.get("/api/brief").status_code == 401


def test_uninvited_person_is_refused(app: FastAPI, client: TestClient) -> None:
    app.dependency_overrides[read_email] = lambda: "brief-stranger@example.com"

    response = client.get("/api/brief")

    assert response.status_code == 403
    assert BRIEF["request"] not in response.text


def test_student_gets_the_brief_and_no_facts(student: TestClient) -> None:
    """Comparing the whole answer also catches a field that was added by mistake."""
    response = student.get("/api/brief")

    assert response.status_code == 200
    assert response.json() == BRIEF
    everything = f"{response.headers} {response.text}"
    assert not any(fact in everything for fact in FACTS)


def test_facts_table_is_never_read(app: FastAPI, student: TestClient) -> None:
    """Facts that are read and then filtered out could still leak one day."""
    statements: list[str] = []
    event.listen(
        app.state.engine,
        "before_cursor_execute",
        lambda *details: statements.append(details[2]),
    )

    assert student.get("/api/brief").status_code == 200

    assert any("FROM brief" in statement for statement in statements)
    assert not any("facts" in statement for statement in statements)


def test_error_shows_no_facts(
    student: TestClient, engine: Engine, caplog: pytest.LogCaptureFixture
) -> None:
    """The brief should always be there, so a missing one is our mistake."""
    caplog.set_level(logging.DEBUG)
    with Session(engine) as session:
        session.execute(delete(Brief))
        session.commit()

    response = student.get("/api/brief")

    assert response.status_code == 500
    assert response.text == "Internal Server Error"
    assert not any(fact in caplog.text for fact in FACTS)
