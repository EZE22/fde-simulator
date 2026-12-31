# Decisions

The main choices so far, and why we made them. Newest first.

## Find leaked facts with a private phrase list (before step 8)
- **Choice:** A script looks for a private list of phrases in every new commit before it's pushed. It shows where a match is, never the phrase. Claude Code's file tools are blocked from the list and the scenario.
- **Why:** The check-standards skill told Claude to open the scenario, which put the hidden facts in the chat. The script doesn't need the scenario at all.
- **Cost:** It misses facts that were reworded, so a person still has to look. It can't run on GitHub, and each computer needs its own copy of the list to push.

## Use SQLAlchemy and Alembic (step 7)
- **Choice:** Python classes describe the tables, and Alembic drafts the migrations that change them. A test fails if the two don't match.
- **Why:** Both are stable and widely used. SQLModel is simpler, but it hasn't reached version 1.0.
- **Cost:** Alembic's drafts can be wrong, so someone has to read every line.

## Run migrations when the container starts (step 7)
- **Choice:** The container updates the database, then starts the app. If the update fails, the app doesn't start.
- **Why:** Render's free plan has no separate step for this, and the old version stays up if something goes wrong.
- **Cost:** It only suits one server. With more than one, two could try to update the database at the same time.

## Only add things in a migration (step 7)
- **Choice:** A migration can add tables and columns, but not rename or remove what an older version uses.
- **Why:** A rollback brings back old code but not the old database, so the old code must still work.
- **Cost:** Removing something takes two releases: one to stop using it, and a later one to remove it.

## Test with a real database (step 7)
- **Choice:** Tests use PostgreSQL in Docker, on the computer and in CI, and build their tables with the real migrations.
- **Why:** A simpler stand-in like SQLite behaves differently, so it could hide a problem.
- **Cost:** Docker has to be running before the tests.

## Start with Render's free database (step 7)
- **Choice:** The database is in render.yaml, and only our own services on Render can reach it.
- **Why:** It costs nothing while we only have made-up data.
- **Cost:** It has no backups and expires after 30 days, and the site can't start without it. We need a paid one before then.

## Scan for secrets with Gitleaks (before step 7)
- **Choice:** Gitleaks checks each commit on the computer, and CI checks the whole history. Our own rule also finds database addresses with passwords.
- **Why:** The other hooks only check file names. It's free, stable, and works the same way in both places.
- **Cost:** Its author only makes security fixes now, so we may need to move to Betterleaks for new kinds of keys. We update its version by hand in two places.

## Replace a leaked secret right away (before step 7)
- **Choice:** If a secret is pushed, we replace it at the service that made it. Deleting the file isn't enough.
- **Why:** The repo is public, so anyone may have copied it, and it stays in the Git history.
- **Cost:** CI keeps failing until the old secret is removed from the history or added to a list of known findings.

## Serve the page from Python on the live site (step 6)
- **Choice:** One Docker image holds the built page and the back end, at one address.
- **Why:** There's one thing to deploy, test, and roll back, and the page and back end always match.
- **Cost:** A small change to the page means building and deploying everything again.

## Allow files into the image one by one (step 6)
- **Choice:** .dockerignore blocks everything, then allows only the files the app needs.
- **Why:** A new private file stays out of the image even if nobody remembers to block it.
- **Cost:** A new folder that the app needs has to be added to the list, or the build fails.

## Host on Render's free plan for now (step 6)
- **Choice:** The hosting settings are in render.yaml, and Render deploys main only after CI passes.
- **Why:** Settings get reviewed like code, and there's nothing to pay for before students use it.
- **Cost:** The app sleeps after 15 minutes, and waking it takes about a minute. It needs a paid plan before the pilot.

## Send health checks through Vite during development (step 5)
- **Choice:** Vite passes /health to the back end, so the browser only sees one address.
- **Why:** The back end doesn't need extra rules about which sites can call it.
- **Cost:** It only works during development. On the live site, Python serves the page instead.

## Check the server's answer before using it (step 5)
- **Choice:** The page shows "ok" only if the request works within 5 seconds and the answer is what we expect.
- **Why:** TypeScript types are gone when the page runs, so they can't catch a bad answer.
- **Cost:** Every problem shows the same message, so finding the cause means opening the browser's developer tools.

## Use ESLint and stay on TypeScript 6 (step 5)
- **Choice:** ESLint replaces the Oxlint setup that comes with Vite, and TypeScript stays below 6.1.
- **Why:** STANDARDS.md asks for ESLint, and its TypeScript plugin doesn't support newer versions yet.
- **Cost:** Dependabot skips newer TypeScript versions until we remove that rule by hand.

## Keep front end tests next to the code (step 5)
- **Choice:** App.test.tsx sits beside App.tsx instead of in a test folder.
- **Why:** It's easy to see which files have tests, and a test moves with its code.
- **Cost:** The back end keeps its tests in their own folder, so the two sides look different.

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
