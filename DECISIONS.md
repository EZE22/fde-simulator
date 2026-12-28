# Decisions

The main choices so far, and why we made them. Newest first.

## Check every Claude Code command (step 4)
- **Choice:** A hook checks each Bash and PowerShell command, and blocks it if the hook itself fails.
- **Why:** A written rule depends on the AI following it. A hook doesn't.
- **Cost:** It reads text, so a command hidden in a script can get past it. The Git hooks and GitHub's rules are the backup.

## Leave tests out of the commit hook (step 4)
- **Choice:** The commit hook checks style, format, and types. CI also runs the tests.
- **Why:** We commit failing tests before the code, and a test hook would block that.
- **Cost:** A broken test shows up in CI instead of at the commit.

## Check for private files twice (step 4)
- **Choice:** One hook checks each commit, and another checks each push.
- **Why:** The repo is public, so a private file is exposed as soon as any branch is pushed.
- **Cost:** The hooks check file names, not contents, and each computer has to install them.

## Protect main on GitHub (step 3)
- **Choice:** Changes to main need a pull request and a passing CI run.
- **Why:** Hooks on a computer can be skipped. GitHub's rules can't be skipped by accident.
- **Cost:** Even a small fix needs a pull request.

## Stop at startup when a setting is wrong (step 3)
- **Choice:** The app checks its settings before it accepts requests, and names the one that's wrong.
- **Why:** A clear error at startup is easier to fix than a strange one later.
- **Cost:** The app won't start at all until the setting is fixed.

## Keep the customer's hidden facts out of the repo (step 1)
- **Choice:** The facts live in a private file that Git ignores. Tests use a different scenario.
- **Why:** Students could read the answers in a public repo.
- **Cost:** The file has no backup on GitHub, so it needs a private one.
