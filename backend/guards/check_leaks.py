"""Find the customer's hidden facts in commits, without ever showing them."""

from pathlib import Path

ROOT = Path(__file__).parents[2]


def read_phrases(path: Path) -> list[str]:
    """Return the phrases to look for, one from each line."""
    raise NotImplementedError


def find_leaks(root: Path, phrases: list[str], commits: list[str]) -> list[str]:
    """Return the places that contain a phrase, but never the phrase itself."""
    raise NotImplementedError


def main() -> int:
    """Print the places to look at, and return 1 to stop the push."""
    raise NotImplementedError
