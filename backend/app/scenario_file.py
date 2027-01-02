"""Read the private scenario file, without ever showing what's in it."""

import json
import sys
from pathlib import Path
from typing import Annotated

from pydantic import (
    BaseModel,
    Field,
    StringConstraints,
    ValidationError,
    field_validator,
)
from pydantic_core import PydanticCustomError

Line = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
]
Paragraph = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]

# Our own words, because Pydantic's messages can include the bad value.
PROBLEMS = {
    "missing": "is missing",
    "string_too_short": "is empty",
    "too_short": "is empty",
    "string_too_long": "is too long",
    "string_pattern_mismatch": "must look like fact-01",
    "repeated_key": "has the same key twice",
}


class ScenarioFileError(Exception):
    """The scenario file is missing or has a mistake."""


class BriefText(BaseModel):
    """What every student may read about the customer."""

    customer_name: Line
    job_title: Line
    company: Line
    about_business: Paragraph
    request: Paragraph


class FactText(BaseModel):
    """One hidden fact."""

    key: Annotated[str, StringConstraints(pattern=r"^fact-[0-9]{2}$")]
    text: Paragraph


class Scenario(BaseModel):
    """Everything in the file."""

    brief: BriefText
    facts: Annotated[list[FactText], Field(min_length=1)]

    @field_validator("facts")
    @classmethod
    def check_keys(cls, facts: list[FactText]) -> list[FactText]:
        """Refuse a repeated key, because one of the facts would be lost."""
        if len({fact.key for fact in facts}) < len(facts):
            raise PydanticCustomError("repeated_key", "A key is repeated.")
        return facts


def read_scenario(path: Path) -> Scenario:
    """Read the file, or explain what's wrong without quoting it."""
    try:
        # Some Windows editors add an invisible mark, which "-sig" removes.
        return Scenario.model_validate(json.loads(path.read_text("utf-8-sig")))
    except OSError as error:
        problem = f"can't be opened ({error.strerror})"
    except UnicodeDecodeError:
        problem = "isn't saved as UTF-8 text"
    except json.JSONDecodeError as error:
        problem = f"isn't valid JSON, near line {error.lineno}"
    except ValidationError as error:
        problem = "has mistakes: " + "; ".join(
            f"{name_field(item['loc'])} {PROBLEMS.get(item['type'], 'is not valid')}"
            for item in error.errors()
        )
    # Raised down here, so the original error, which quotes the file, isn't attached.
    raise ScenarioFileError(f"The scenario file {problem}.")


def name_field(location: tuple[int | str, ...]) -> str:
    """Turn a place like ("facts", 2, "text") into "facts, item 3, text"."""
    names = [f"item {part + 1}" if isinstance(part, int) else part for part in location]
    return ", ".join(names) or "the top level"


def main() -> int:
    """Check a file from the command line."""
    try:
        read_scenario(Path(sys.argv[1]))
    except ScenarioFileError as error:
        print(error)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
