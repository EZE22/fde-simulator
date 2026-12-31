"""Tests for finding hidden facts. Every phrase here is made up."""

import subprocess
from pathlib import Path

import pytest

from guards import check_leaks
from guards.check_leaks import find_leaks, main, read_phrases

PHRASES = ["purple giraffe", "41 llamas"]


def commit(folder: Path, name: str, text: str, message: str = "change") -> None:
    """Commit one file."""
    (folder / name).write_text(text, encoding="utf-8")
    # CI has no Git name or email, so each command brings its own.
    identity = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
    for command in (["add", name], ["commit", "--quiet", "-m", message]):
        subprocess.run(["git", *identity, *command], cwd=folder, check=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """Make a new repo with one safe commit."""
    subprocess.run(["git", "init", "--quiet"], cwd=tmp_path, check=True)
    commit(tmp_path, "README.md", "Nothing secret.\n")
    return tmp_path


def test_safe_commits_pass(repo: Path) -> None:
    assert find_leaks(repo, PHRASES, ["HEAD"]) == []


def test_phrase_in_a_file_is_found(repo: Path) -> None:
    """Capital letters don't matter, and only the place is reported."""
    commit(repo, "notes.md", "First line\nShe owns 41 LLAMAS today.\n")

    [place] = find_leaks(repo, PHRASES, ["HEAD"])

    assert place.startswith("notes.md:2 in commit ")
    assert "llamas" not in place.casefold()


def test_deleted_phrase_is_still_found(repo: Path) -> None:
    """The old commit becomes public too."""
    commit(repo, "notes.md", "purple giraffe\n")
    commit(repo, "notes.md", "Removed.\n")

    assert len(find_leaks(repo, PHRASES, ["HEAD"])) == 1


def test_phrase_in_a_commit_message_is_found(repo: Path) -> None:
    commit(repo, "notes.md", "Safe.\n", message="feat: add the Purple Giraffe")

    [place] = find_leaks(repo, PHRASES, ["HEAD"])

    assert place.startswith("the message of commit ")
    assert "giraffe" not in place.casefold()


def test_lock_files_are_ignored(repo: Path) -> None:
    commit(repo, "uv.lock", "41 llamas\n")

    assert find_leaks(repo, PHRASES, ["HEAD"]) == []


def test_no_new_commits_passes(repo: Path) -> None:
    assert find_leaks(repo, PHRASES, ["HEAD", "--not", "HEAD"]) == []


def test_git_failure_is_an_error(repo: Path) -> None:
    """An error stops the push, which is safer than guessing."""
    with pytest.raises(RuntimeError, match="not checked"):
        find_leaks(repo, PHRASES, ["no-such-branch"])


def test_list_ignores_blank_lines(tmp_path: Path) -> None:
    """A blank line would match everything."""
    path = tmp_path / "private_phrases.txt"
    path.write_text("purple giraffe\n\n  41 llamas  \n", encoding="utf-8-sig")

    assert read_phrases(path) == PHRASES


@pytest.mark.parametrize(
    ("phrases", "exit_code", "message"),
    [
        (None, 1, "not checked"),
        ("\n", 1, "not checked"),
        ("purple giraffe", 1, "Possible hidden fact: notes.md:1"),
        ("41 llamas", 0, ""),
    ],
)
def test_exit_code_tells_git_what_to_do(
    phrases: str | None,
    exit_code: int,
    message: str,
    repo: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    commit(repo, "notes.md", "purple giraffe\n")
    if phrases is not None:
        (repo / "private_phrases.txt").write_text(phrases, encoding="utf-8")
    monkeypatch.setattr(check_leaks, "ROOT", repo)
    monkeypatch.setattr("sys.argv", ["check_leaks", "HEAD"])

    assert main() == exit_code

    output = capsys.readouterr().out
    assert message in output
    assert "giraffe" not in output
