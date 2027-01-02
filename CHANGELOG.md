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
- A web page that shows if the back end is running, with a clear message when it can't be reached
- Front end checks on every pull request and before each commit, and weekly updates for its packages
- One Docker image that runs the page and the back end, built and checked on every pull request
- Hosting settings for Render, with steps to deploy and roll back
- Secret scanning before each commit, and of the whole Git history on every pull request
- A PostgreSQL database with a projects table, changed only through migrations that run before the app starts
- Tests that use a real database on your computer and on every pull request
- A check for the customer's hidden facts before every push, which shows only where a problem is
- Sign-in with Firebase, including password resets, with no way for people to create their own account
- An invite list with student and trainer roles, which the back end checks on every request
- A trainer page to see, add, and remove people
- A page that shows students the customer's brief
- A private scenario file, loaded into the database at every start, with a command that checks it without showing its text
- A made-up sample customer for development and tests

### Changed
- The page asks people to sign in, instead of showing if the back end is running
- The live site no longer shows the API docs
- Three new required settings: FIRST_TRAINER_EMAIL, FIREBASE_PROJECT_ID, and SCENARIO_FILE

### Fixed
- The check-standards skill no longer opens the private scenario, and Claude Code's file tools are blocked from it
- Database errors no longer show the row that was rejected
- People whose sign-in has ended are asked to sign in again, instead of being told that the server can't be reached
