"""Stop a Claude Code command that would get around the project's guards."""


def find_problem(command: str) -> str | None:
    """Return the reason to stop the command, or None if it is safe."""
    raise NotImplementedError


def main() -> int:
    """Read the command from Claude Code and return 2 to block it."""
    raise NotImplementedError
