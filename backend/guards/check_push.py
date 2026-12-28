"""Stop a push that would change main or publish a private file."""

import os
import re
import subprocess
import sys
from collections.abc import Iterable

# Keep these two patterns the same as the ones in .pre-commit-config.yaml.
PRIVATE_FILE = re.compile(r"(?i)(^|/)(\.env(\..*)?|private_[^/]*)$")
ALLOWED_FILE = re.compile(r"(^|/)\.env\.example$")


def find_problems(remote_branch: str, file_names: Iterable[str]) -> list[str]:
    """Return a message for each reason to stop the push."""
    problems = []
    if remote_branch == "refs/heads/main":
        problems.append("Push to main blocked. Open a pull request instead.")
    for name in sorted(set(file_names)):
        if PRIVATE_FILE.search(name) and not ALLOWED_FILE.search(name):
            problems.append(f"Private file in an unpushed commit: {name}")
    return problems


def unpushed_files() -> list[str]:
    """List every file touched by commits that are not on GitHub yet."""
    # Check all local branches, because one push can send several of them.
    command = ["git", "log", "--name-only", "--format=", "-z"]
    commits = ["HEAD", "--branches", "--not", "--remotes"]
    result = subprocess.run(
        [*command, *commits], capture_output=True, encoding="utf-8", check=True
    )
    return [name for name in result.stdout.split("\0") if name]


def main() -> int:
    """Print any problems and return 1 so that Git cancels the push."""
    remote_branch = os.environ.get("PRE_COMMIT_REMOTE_BRANCH", "")
    problems = find_problems(remote_branch, unpushed_files())
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
