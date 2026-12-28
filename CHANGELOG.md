# Changelog

Notable changes to FDE Simulator, newest first.

## Unreleased

### Added
- Project intent, plan, standards, and working rules
- Example environment file
- Ignore rules that keep the private scenario and secrets out of the repo
- Back end with a health check at /health
- Settings that are checked at startup, with an error that names what's wrong
- Automatic checks on every pull request, and weekly package updates
- Git hooks that block private files and pushes to main, and check style, format, and types before each commit
- A guard that stops Claude Code from skipping the Git hooks, pushing to main, staging private files, or merging pull requests
- A Claude Code skill that checks a branch against STANDARDS.md
