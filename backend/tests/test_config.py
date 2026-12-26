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
