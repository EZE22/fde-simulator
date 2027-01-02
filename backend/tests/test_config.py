"""Tests for loading settings."""

import pytest
from fastapi.testclient import TestClient

from app.config import SettingsError, load_settings
from app.main import app


def test_app_does_not_start_when_a_setting_is_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Stopping at startup is safer than failing later, during a meeting."""
    monkeypatch.delenv("ENVIRONMENT", raising=False)

    with pytest.raises(SettingsError, match="ENVIRONMENT"), TestClient(app):
        pass


def test_settings_error_hides_the_bad_value(monkeypatch: pytest.MonkeyPatch) -> None:
    """A mistyped secret must not end up in the logs."""
    monkeypatch.setenv("ENVIRONMENT", "my-secret")

    with pytest.raises(SettingsError) as caught:
        load_settings()

    assert "my-secret" not in str(caught.value)


def test_app_starts_when_settings_are_valid(monkeypatch: pytest.MonkeyPatch) -> None:
    """Valid settings must not block startup."""
    monkeypatch.setenv("ENVIRONMENT", "test")

    with TestClient(app) as client:
        assert client.get("/health").status_code == 200


def test_app_does_not_start_without_a_database_address(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A missing database must stop a deploy, not a student's meeting."""
    monkeypatch.setenv("ENVIRONMENT", "test")
    monkeypatch.delenv("DATABASE_URL")

    with pytest.raises(SettingsError, match="DATABASE_URL"), TestClient(app):
        pass


def test_wrong_database_address_hides_the_password(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The error names the setting, but never shows the password."""
    monkeypatch.setenv("ENVIRONMENT", "test")
    monkeypatch.setenv("DATABASE_URL", "mysql://app:made-up@localhost/fde")

    with pytest.raises(SettingsError, match="DATABASE_URL") as caught:
        load_settings()

    assert "made-up" not in str(caught.value)


def test_printed_settings_hide_the_password(monkeypatch: pytest.MonkeyPatch) -> None:
    """Settings that end up in a log must not give away the password."""
    monkeypatch.setenv("ENVIRONMENT", "test")
    monkeypatch.setenv("DATABASE_URL", "postgresql://app:made-up@localhost/fde")

    printed = repr(load_settings())

    assert "database_url" in printed
    assert "made-up" not in printed


def test_app_does_not_start_without_a_first_trainer(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Without a trainer, nobody could invite anyone."""
    monkeypatch.setenv("ENVIRONMENT", "test")
    monkeypatch.delenv("FIRST_TRAINER_EMAIL", raising=False)

    with pytest.raises(SettingsError, match="FIRST_TRAINER_EMAIL"), TestClient(app):
        pass


def test_wrong_trainer_email_is_hidden(monkeypatch: pytest.MonkeyPatch) -> None:
    """A mistyped email could still be a real person's name."""
    monkeypatch.setenv("ENVIRONMENT", "test")
    monkeypatch.setenv("FIRST_TRAINER_EMAIL", "sam.example.com")

    with pytest.raises(SettingsError, match="FIRST_TRAINER_EMAIL") as caught:
        load_settings()

    assert "sam" not in str(caught.value)


def test_trainer_email_becomes_lower_case(monkeypatch: pytest.MonkeyPatch) -> None:
    """The database only accepts lower case."""
    monkeypatch.setenv("ENVIRONMENT", "test")
    monkeypatch.setenv("FIRST_TRAINER_EMAIL", " Trainer@Example.com ")

    email = load_settings().first_trainer_email

    assert email.get_secret_value() == "trainer@example.com"
    assert "example.com" not in repr(email)


@pytest.mark.parametrize("value", [None, ""], ids=["missing", "empty"])
def test_app_does_not_start_without_a_firebase_project(
    monkeypatch: pytest.MonkeyPatch, value: str | None
) -> None:
    """Without it, nobody could sign in."""
    monkeypatch.setenv("ENVIRONMENT", "test")
    if value is None:
        monkeypatch.delenv("FIREBASE_PROJECT_ID", raising=False)
    else:
        monkeypatch.setenv("FIREBASE_PROJECT_ID", value)

    with pytest.raises(SettingsError, match="FIREBASE_PROJECT_ID"), TestClient(app):
        pass


def test_app_does_not_start_without_a_scenario_file(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Without it, there would be no customer to meet."""
    monkeypatch.setenv("ENVIRONMENT", "test")
    monkeypatch.delenv("SCENARIO_FILE", raising=False)

    with pytest.raises(SettingsError, match="SCENARIO_FILE"), TestClient(app):
        pass
