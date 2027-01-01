"""Tests for reading the scenario file without showing what's in it."""

import json
import sys
import traceback
from pathlib import Path
from typing import Any

import pytest

from app.scenario_file import ScenarioFileError, main, read_scenario

SAMPLE = Path(__file__).parent.parent / "sample_scenario.json"
SECRET = "made-up secret"


def make_scenario(**changes: Any) -> dict[str, Any]:
    """Make a good scenario, with some parts changed."""
    brief = {
        "customer_name": "Ana",
        "job_title": "Owner",
        "company": "Ana's Cafe",
        "about_business": "We sell coffee.",
        "request": "I want a website.",
    }
    return {"brief": brief, "facts": [{"key": "fact-01", "text": SECRET}]} | changes


def test_sample_file_is_good() -> None:
    scenario = read_scenario(SAMPLE)

    assert scenario.brief.customer_name == "Sam Rivera"
    assert [fact.key for fact in scenario.facts] == ["fact-01", "fact-02", "fact-03"]


def test_file_from_a_windows_editor_is_read(tmp_path: Path) -> None:
    """Some of them add an invisible mark at the start."""
    path = tmp_path / "scenario.json"
    path.write_text(json.dumps(make_scenario()), encoding="utf-8-sig")

    assert read_scenario(path).brief.customer_name == "Ana"


@pytest.mark.parametrize(
    ("content", "problem"),
    [
        (f'{{\n"brief": "{SECRET}" oops', "isn't valid JSON, near line 2"),
        (json.dumps([SECRET]), "the top level is not valid"),
        (json.dumps({"facts": make_scenario()["facts"]}), "brief is missing"),
        (json.dumps(make_scenario(brief=SECRET)), "brief is not valid"),
        (
            json.dumps(make_scenario(brief={"customer_name": SECRET * 10})),
            "brief, customer_name is too long; brief, job_title is missing",
        ),
        (json.dumps(make_scenario(facts=[])), "facts is empty"),
        (
            json.dumps(make_scenario(facts=[{"key": "fact-01", "text": " "}])),
            "facts, item 1, text is empty",
        ),
        (
            json.dumps(make_scenario(facts=[{"key": SECRET, "text": SECRET}])),
            "facts, item 1, key must look like fact-01",
        ),
        (
            json.dumps(make_scenario(facts=make_scenario()["facts"] * 2)),
            "facts has the same key twice",
        ),
    ],
    ids=[
        "broken JSON",
        "a list",
        "no brief",
        "brief is not an object",
        "name too long",
        "no facts",
        "empty fact",
        "bad key",
        "same key twice",
    ],
)
def test_mistake_is_named_but_never_quoted(
    tmp_path: Path, content: str, problem: str
) -> None:
    path = tmp_path / "scenario.json"
    path.write_text(content, encoding="utf-8")

    with pytest.raises(ScenarioFileError) as caught:
        read_scenario(path)

    assert problem in str(caught.value)
    # A crash prints the whole chain of errors, so check all of it.
    assert SECRET not in "".join(traceback.format_exception(caught.value))


def test_missing_file_is_named(tmp_path: Path) -> None:
    with pytest.raises(ScenarioFileError, match="can't be opened"):
        read_scenario(tmp_path / "nothing.json")


def test_wrong_kind_of_file_is_named(tmp_path: Path) -> None:
    path = tmp_path / "scenario.json"
    path.write_bytes(b"\xff\xfe\xfa")

    with pytest.raises(ScenarioFileError, match="isn't saved as UTF-8"):
        read_scenario(path)


@pytest.mark.parametrize(
    ("facts", "exit_code", "output"),
    [
        (make_scenario()["facts"], 0, "OK\n"),
        ([SECRET], 1, "The scenario file has mistakes: facts, item 1 is not valid.\n"),
    ],
    ids=["good", "bad"],
)
def test_check_command_prints_only_the_result(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    facts: list[Any],
    exit_code: int,
    output: str,
) -> None:
    path = tmp_path / "scenario.json"
    path.write_text(json.dumps(make_scenario(facts=facts)), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["scenario_file", str(path)])

    assert main() == exit_code
    assert capsys.readouterr().out == output
