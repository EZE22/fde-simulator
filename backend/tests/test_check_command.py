import io
import json

import pytest

from guards.check_command import find_problem, main


@pytest.mark.parametrize(
    "command",
    [
        "git commit --no-verify -m x",
        "git commit -nm x",
        "git -c core.hooksPath=none commit -m x",
        "$env:SKIP='lint'; git commit -m x",
        "uv run pre-commit uninstall",
    ],
)
def test_skipping_hooks_is_blocked(command: str) -> None:
    assert find_problem(command) == "Do not skip the Git hooks."


@pytest.mark.parametrize(
    "command",
    [
        "git push origin main",
        "git push origin HEAD:main",
        "git push --all",
        "cd backend && git push origin main",
        "& 'C:\\Git\\cmd\\git.exe' push origin main",
    ],
)
def test_push_to_main_is_blocked(command: str) -> None:
    assert find_problem(command) == "Do not push to main. Open a pull request instead."


@pytest.mark.parametrize(
    ("command", "file_name"),
    [
        ("git add -f private_test.md", "private_test.md"),
        ("git add backend\\.env", "backend/.env"),
    ],
)
def test_private_file_is_blocked(command: str, file_name: str) -> None:
    assert find_problem(command) == f"Do not commit a private file: {file_name}"


def test_merge_is_blocked() -> None:
    assert find_problem("gh pr merge 5") == "A person approves every merge."


@pytest.mark.parametrize(
    "command",
    [
        "git status",
        "git push origin step-04-guards",
        "git add .env.example",
        "git commit -m 'feat: add main page'",
        "git log main..HEAD && git push origin step-04-guards",
        "uv run pytest",
    ],
)
def test_safe_command_is_allowed(command: str) -> None:
    assert find_problem(command) is None


@pytest.mark.parametrize(
    ("command", "exit_code"), [("git push origin main", 2), ("git status", 0)]
)
def test_exit_code_tells_claude_code_what_to_do(
    command: str, exit_code: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    message = json.dumps({"tool_input": {"command": command}})
    monkeypatch.setattr("sys.stdin", io.StringIO(message))

    assert main() == exit_code


def test_unreadable_message_is_an_error(monkeypatch: pytest.MonkeyPatch) -> None:
    # An error makes Claude Code block the command, because onFailure is "block".
    monkeypatch.setattr("sys.stdin", io.StringIO("not json"))

    with pytest.raises(json.JSONDecodeError):
        main()
