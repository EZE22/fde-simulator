# Production Standards

## Code
- Type hints on every function, and a docstring on every public function and class
- Small, single-purpose functions with clear names and no clever tricks
- Comments explain why, not what
- Back end: Ruff for lint and format, mypy for type checks
- Front end: TypeScript, ESLint, and Prettier
- All checks run in CI. Style, format, and type checks also run before each commit.

## Dependencies
- Pinned versions in a lock file, with runtime and dev dependencies kept separate
- Dependabot, pip-audit, and npm audit flag known security issues

## Config and secrets
- All settings come from environment variables and are validated once at startup
- .env.example is committed, and .env is ignored by Git
- Secrets never appear in code, logs, errors, or commits

## Model safety
- Validate model output and tool arguments against a schema before using them
- Every model call has a timeout and a limited retry
- Every loop has a hard step limit and a clear stop reason

## Errors
- Log enough to find the cause, and show the user a safe, clear message
- If Dana or the coach fails, the meeting stays saved and the student can try again

## Logging
- Structured logs for each step, with an ID that traces one session
- No full prompts, student messages, hidden facts, or secrets

## Tests
- Unit tests for every piece, including failures, timeouts, and step limits
- A coverage floor that rises over time
- Evals for all AI behavior, with a cost limit

## Docs
- README with setup, run, and test steps
- A runbook for common failures, and a CHANGELOG
- A short decision note for each design choice

## Delivery
- One Linear issue, one branch, and one pull request per PLAN.md step
- Conventional commits, such as feat: add health check
- Merge only when CI is green and a person has reviewed every line. That person's merge counts as the approval, because GitHub doesn't let authors approve their own pull requests.
