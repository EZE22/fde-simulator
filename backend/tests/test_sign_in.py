"""Tests for who can use the app. They never contact Firebase."""

import logging
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from app.invites import add_invite, find_invite
from app.main import create_app
from app.sign_in import TrainerOnly

STUDENT = "sign-in-student@example.com"
TRAINER = "sign-in-trainer@example.com"
STRANGER = "sign-in-stranger@example.com"

# Made up for each test run. Firebase signs real tokens with Google's keys.
GOOGLE_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
OTHER_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)


def make_token(
    email: str = STUDENT,
    key: rsa.RSAPrivateKey | str = GOOGLE_KEY,
    key_id: str = "key-1",
    algorithm: str = "RS256",
    **changes: Any,
) -> str:
    """Make a token like Firebase's, with some parts changed."""
    now = datetime.now(UTC)
    claims = {
        "iss": "https://securetoken.google.com/fde-test",
        "aud": "fde-test",
        "sub": "user-1",
        "iat": now,
        "exp": now + timedelta(hours=1),
        "email": email,
    }
    return jwt.encode(claims | changes, key, algorithm, headers={"kid": key_id})


def sign_in(token: str) -> dict[str, str]:
    """Send a token the way the browser will."""
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def app(engine: Engine, monkeypatch: pytest.MonkeyPatch) -> FastAPI:
    """Build an app that has a trainer endpoint and trusts our made-up key."""
    public_key = jwt.algorithms.RSAAlgorithm.to_jwk(
        GOOGLE_KEY.public_key(), as_dict=True
    )
    keys = {"keys": [public_key | {"kid": "key-1", "use": "sig"}]}
    monkeypatch.setattr(jwt.PyJWKClient, "fetch_data", lambda _: keys)
    monkeypatch.setenv("ENVIRONMENT", "test")

    with Session(engine) as session:
        add_invite(session, STUDENT, "student")
        add_invite(session, TRAINER, "trainer")

    app = create_app()

    @app.get("/test/trainers")
    def read_trainer_page(person: TrainerOnly) -> str:
        return person.role

    return app


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    """Start the app, so its settings and database are ready."""
    with TestClient(app) as client:
        yield client


@pytest.mark.parametrize(
    ("email", "role"), [(STUDENT, "student"), (TRAINER, "trainer")]
)
def test_invited_person_sees_their_role(
    client: TestClient, email: str, role: str
) -> None:
    response = client.get("/api/me", headers=sign_in(make_token(email)))

    assert response.status_code == 200
    assert response.json() == {"email": email, "role": role}


def test_letter_case_in_the_token_does_not_matter(client: TestClient) -> None:
    response = client.get("/api/me", headers=sign_in(make_token(STUDENT.upper())))

    assert response.status_code == 200


def test_missing_token_is_refused(client: TestClient) -> None:
    assert client.get("/api/me").status_code == 401


@pytest.mark.parametrize(
    "token",
    [
        "not-a-token",
        make_token(key=OTHER_KEY),
        make_token(key_id="key-2"),
        make_token(exp=datetime.now(UTC) - timedelta(minutes=1)),
        make_token(aud="other-project"),
        make_token(iss="https://securetoken.google.com/other-project"),
        make_token(email=""),
        make_token(key="", algorithm="none"),
    ],
    ids=[
        "nonsense",
        "signed by someone else",
        "unknown key",
        "expired",
        "another project",
        "another issuer",
        "no email",
        "not signed",
    ],
)
def test_bad_token_is_refused(client: TestClient, token: str) -> None:
    response = client.get("/api/me", headers=sign_in(token))

    assert response.status_code == 401


def test_uninvited_person_is_refused(client: TestClient) -> None:
    """Firebase knows them, but they aren't on our list."""
    response = client.get("/api/me", headers=sign_in(make_token(STRANGER)))

    assert response.status_code == 403


def test_removed_person_is_refused_at_once(client: TestClient, engine: Engine) -> None:
    """Their token still works for up to an hour, so the list must decide."""
    headers = sign_in(make_token())
    assert client.get("/api/me", headers=headers).status_code == 200

    with Session(engine) as session:
        session.delete(find_invite(session, STUDENT))
        session.commit()

    assert client.get("/api/me", headers=headers).status_code == 403


@pytest.mark.parametrize(
    ("email", "status"), [(STUDENT, 403), (STRANGER, 403), (TRAINER, 200)]
)
def test_only_trainers_can_open_a_trainer_endpoint(
    client: TestClient, email: str, status: int
) -> None:
    response = client.get("/test/trainers", headers=sign_in(make_token(email)))

    assert response.status_code == status


def test_role_in_the_token_is_ignored(client: TestClient) -> None:
    """Only our database decides who is a trainer."""
    token = make_token(role="trainer")

    assert client.get("/test/trainers", headers=sign_in(token)).status_code == 403


def test_missing_google_keys_are_our_problem(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A 401 would tell people to sign in again, which wouldn't help."""

    def fail(_: jwt.PyJWKClient) -> None:
        raise jwt.PyJWKClientConnectionError

    monkeypatch.setattr(jwt.PyJWKClient, "fetch_data", fail)

    response = client.get("/api/me", headers=sign_in(make_token()))

    assert response.status_code == 503


def test_logs_hide_tokens_and_emails(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    token = make_token(STRANGER)

    client.get("/api/me", headers=sign_in(token))
    client.get("/api/me", headers=sign_in(token + "x"))

    assert token not in caplog.text
    assert STRANGER not in caplog.text


def test_log_says_why_nobody_can_sign_in(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """With the wrong project ID, or no keys, every sign-in fails."""

    def fail(_: jwt.PyJWKClient) -> None:
        raise jwt.PyJWKClientConnectionError

    client.get("/api/me", headers=sign_in(make_token(aud="other-project")))
    monkeypatch.setattr(jwt.PyJWKClient, "fetch_data", fail)
    client.get("/api/me", headers=sign_in(make_token(key_id="key-3")))

    assert "InvalidAudienceError" in caplog.text
    assert "PyJWKClientConnectionError" in caplog.text
