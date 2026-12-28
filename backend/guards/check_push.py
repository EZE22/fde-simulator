"""Stop a push that would change main or publish a private file."""

from collections.abc import Iterable


def find_problems(remote_branch: str, file_names: Iterable[str]) -> list[str]:
    """Return a message for each reason to stop the push."""
    raise NotImplementedError


def unpushed_files() -> list[str]:
    """List every file touched by commits that are not on GitHub yet."""
    raise NotImplementedError


def main() -> int:
    """Print any problems and return 1 so that Git cancels the push."""
    raise NotImplementedError
