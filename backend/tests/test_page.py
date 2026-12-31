"""Tests for serving the web page."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import main


@pytest.fixture
def page_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Use a small stand-in page, so no test needs a front end build."""
    (tmp_path / "index.html").write_text("<h1>Test page</h1>")
    monkeypatch.setattr(main, "PAGE_DIR", tmp_path)
    return tmp_path


@pytest.mark.usefixtures("page_dir")
def test_production_serves_the_page(monkeypatch: pytest.MonkeyPatch) -> None:
    """The live site has one address for the page and the health check."""
    monkeypatch.setenv("ENVIRONMENT", "production")

    with TestClient(main.create_app()) as client:
        page = client.get("/")
        health = client.get("/health")

    assert page.status_code == 200
    assert "Test page" in page.text
    assert health.json() == {"status": "ok"}


@pytest.mark.usefixtures("page_dir")
def test_development_does_not_serve_the_page(monkeypatch: pytest.MonkeyPatch) -> None:
    """Vite serves the page during development, so an old build can't show up."""
    monkeypatch.setenv("ENVIRONMENT", "development")

    with TestClient(main.create_app()) as client:
        page = client.get("/")

    assert page.status_code == 404


def test_missing_page_stops_production(
    page_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A deploy with no page must fail before it replaces the working one."""
    monkeypatch.setenv("ENVIRONMENT", "production")
    (page_dir / "index.html").unlink()
    page_dir.rmdir()

    with (
        pytest.raises(RuntimeError, match="does not exist"),
        TestClient(main.create_app()),
    ):
        pass


@pytest.mark.usefixtures("page_dir")
@pytest.mark.parametrize("path", ["/docs", "/redoc", "/openapi.json"])
def test_live_site_hides_the_docs(monkeypatch: pytest.MonkeyPatch, path: str) -> None:
    """They would show strangers every address to try."""
    monkeypatch.setenv("ENVIRONMENT", "production")

    with TestClient(main.create_app()) as client:
        assert client.get(path).status_code == 404


def test_docs_work_during_development(monkeypatch: pytest.MonkeyPatch) -> None:
    """You need them to try endpoints by hand."""
    monkeypatch.setenv("ENVIRONMENT", "development")

    with TestClient(main.create_app()) as client:
        assert client.get("/docs").status_code == 200
        assert "/api/me" in client.get("/openapi.json").text
