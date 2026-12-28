"""Stop a Claude Code command that would get around the project's guards."""

import json
import re
import sys

from guards.check_push import ALLOWED_FILE, PRIVATE_FILE

SKIPS_HOOKS = re.compile(
    r"(?i)--no-veri|core\.hookspath|\bskip\s*=|pre-commit(\.exe)?\s+uninstall"
    r"|\bgit\b.*\bcommit\b.*\s-[a-z]*n[a-z]*\b"
)
PUSHES_MAIN = re.compile(
    r"\bgit\b.*\bpush\b.*(--all|--branches|--mirror|[\s:/+\"']main(?=$|[\s\"']))"
)
MERGES = re.compile(r"\bgh\b.*\bpr\s+merge\b")
STAGES_FILES = re.compile(r"\bgit\b.*\b(add|stage|commit)\b")


def find_problem(command: str) -> str | None:
    """Return the reason to stop the command, or None if it is safe."""
    # One line can hold several commands, so check each one alone.
    for part in re.split(r"[;&|\n]+", command):
        if SKIPS_HOOKS.search(part):
            return "Do not skip the Git hooks."
        if PUSHES_MAIN.search(part):
            return "Do not push to main. Open a pull request instead."
        if MERGES.search(part):
            return "A person approves every merge."
        if STAGES_FILES.search(part):
            for word in re.split(r"[\s\"'=]+", part.replace("\\", "/")):
                if PRIVATE_FILE.search(word) and not ALLOWED_FILE.search(word):
                    return f"Do not commit a private file: {word}"
    return None


def main() -> int:
    """Read the command from Claude Code and return 2 to block it."""
    problem = find_problem(json.load(sys.stdin)["tool_input"]["command"])
    if problem is None:
        return 0
    # Claude Code shows Claude the error output as the reason.
    print(problem, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
