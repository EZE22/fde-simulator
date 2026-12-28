import subprocess
from pathlib import Path

import pytest

from guards.check_push import find_problems, main, unpushed_files


def run_git(folder: Path, *args: str) -> None:
    # CI has no Git name or email, so each command brings its own.
    identity = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
    subprocess.run(["git", *identity, *args], cwd=folder, check=True)


def test_push_to_main_is_blocked() -> None:
    problems = find_problems("refs/heads/main", [])

    assert problems == ["Push to main blocked. Open a pull request instead."]


def test_push_to_another_branch_is_allowed() -> None:
    assert find_problems("refs/heads/step-04-guards", ["README.md"]) == []


@pytest.mark.parametrize(
    "name", [".env", "backend/.env.local", "private_test.md", "docs/Private_Test.md"]
)
def test_private_file_is_blocked(name: str) -> None:
    problems = find_problems("refs/heads/step-04-guards", [name])

    assert problems == [f"Private file in an unpushed commit: {name}"]


@pytest.mark.parametrize("name", [".env.example", "my_private_notes.md"])
def test_safe_file_is_allowed(name: str) -> None:
    assert find_problems("refs/heads/step-04-guards", [name]) == []


def test_deleted_file_is_still_found(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Deleting a file later does not remove it from the history we would push.
    run_git(tmp_path, "init", "--quiet")
    (tmp_path / "private_test.md").write_text("dummy")
    run_git(tmp_path, "add", "private_test.md")
    run_git(tmp_path, "commit", "--quiet", "-m", "add")
    run_git(tmp_path, "rm", "--quiet", "private_test.md")
    run_git(tmp_path, "commit", "--quiet", "-m", "delete")
    monkeypatch.chdir(tmp_path)

    assert "private_test.md" in unpushed_files()


@pytest.mark.parametrize(
    ("remote_branch", "exit_code"),
    [("refs/heads/main", 1), ("refs/heads/step-04-guards", 0)],
)
def test_exit_code_tells_git_what_to_do(
    remote_branch: str, exit_code: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PRE_COMMIT_REMOTE_BRANCH", remote_branch)
    monkeypatch.setattr("guards.check_push.unpushed_files", list)

    assert main() == exit_code


def test_git_failure_is_an_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # An error makes Git cancel the push, which is safer than guessing.
    monkeypatch.chdir(tmp_path)

    with pytest.raises(subprocess.CalledProcessError):
        unpushed_files()
