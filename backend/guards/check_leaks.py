"""Find the customer's hidden facts in commits, without ever showing them."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
# Every commit that isn't on main yet. A phrase that was added and then deleted
# still counts, because the old commit becomes public too.
NEW_COMMITS = ["HEAD", "--branches", "--not", "origin/main"]
# Lock files are full of random numbers, which would cause false alarms.
FILES = [".", ":!*uv.lock", ":!*package-lock.json"]


def read_phrases(path: Path) -> list[str]:
    """Return the phrases to look for, one from each line."""
    if not path.exists():
        return []
    # Notepad can add a hidden mark at the start, which "utf-8-sig" removes.
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    return [line.strip() for line in lines if line.strip()]


def run_git(root: Path, *arguments: str, text: str = "") -> str:
    """Run a Git command and return its output."""
    result = subprocess.run(
        ["git", *arguments],
        cwd=root,
        input=text.encode(),
        capture_output=True,
        check=False,
    )
    # git grep returns 1 when it finds nothing.
    if result.returncode > 1:
        raise RuntimeError(f"git {arguments[0]} failed, so leaks were not checked.")
    return result.stdout.decode(errors="replace")


def find_leaks(root: Path, phrases: list[str], commits: list[str]) -> list[str]:
    """Return the places that contain a phrase, but never the phrase itself."""
    log = run_git(root, "log", "--reverse", "-z", "--format=%H%n%B", *commits)
    messages = dict(entry.split("\n", 1) for entry in log.split("\0") if entry)
    if not messages:
        return []

    places = [
        f"the message of commit {commit[:7]}"
        for commit, message in messages.items()
        if any(phrase.casefold() in message.casefold() for phrase in phrases)
    ]
    options = ["-I", "-i", "-n", "-z", "--fixed-strings", "-f", "-"]
    found = run_git(
        root, "grep", *options, *messages, "--", *FILES, text="\n".join(phrases)
    )
    # A line stays in every later commit, so only report where it first appears.
    first_commits: dict[str, str] = {}
    for line in filter(None, found.split("\n")):
        place, number, _ = line.split("\0", 2)
        commit, name = place.split(":", 1)
        first_commits.setdefault(f"{name}:{number}", commit)
    return places + [
        f"{name} in commit {commit[:7]}" for name, commit in first_commits.items()
    ]


def main() -> int:
    """Print the places to look at, and return 1 to stop the push."""
    phrases = read_phrases(ROOT / "private_phrases.txt")
    if not phrases:
        print("Leaks not checked: private_phrases.txt is missing or empty.")
        return 1
    places = find_leaks(ROOT, phrases, sys.argv[1:] or NEW_COMMITS)
    for place in places:
        print(f"Possible hidden fact: {place}")
    return 1 if places else 0


if __name__ == "__main__":
    sys.exit(main())
