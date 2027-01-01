"""Read the private scenario file, without ever showing what's in it."""

from pathlib import Path

from pydantic import BaseModel


class ScenarioFileError(Exception):
    """The scenario file is missing or has a mistake."""


class BriefText(BaseModel):
    """What every student may read about the customer."""

    customer_name: str
    job_title: str
    company: str
    about_business: str
    request: str


class FactText(BaseModel):
    """One hidden fact."""

    key: str
    text: str


class Scenario(BaseModel):
    """Everything in the file."""

    brief: BriefText
    facts: list[FactText]


def read_scenario(path: Path) -> Scenario:
    """Read the file, or explain what's wrong without quoting it."""
    raise NotImplementedError


def main() -> int:
    """Check a file from the command line."""
    raise NotImplementedError
