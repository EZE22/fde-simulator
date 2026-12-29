# FDE Simulator

A practice tool for people learning to be Forward Deployed Engineers (FDEs). Students run a discovery meeting with an AI customer, write the requirements, and get feedback based on what was said in the meeting.

## Status

In development. The live site is https://fde-simulator.onrender.com. For now, it's a bare web page that checks that the back end is running. The practice meeting isn't built yet.

The site sleeps when nobody is using it, so the first visit can take about a minute.

## How release 1 works

1. The student meets Dana, who manages customer service at a fictional online furniture store and asks for a chatbot.
2. The student interviews Dana in a timed text chat.
3. The student writes a requirements document, and Dana reviews it.
4. A coach scores the work, using quotes from the meeting as evidence.
5. The trainer sees what the class missed.

All customers and data are fictional.

## Planned stack

- Back end: Python with FastAPI
- Front end: React with TypeScript
- Database: PostgreSQL
- AI: Claude API
- Sign-in: Firebase Authentication
- Hosting: Render, using Docker

## Setup, run, and test

You need [uv](https://docs.astral.sh/uv/getting-started/installation/), which also installs Python for you, [Node.js](https://nodejs.org/) 26, and [Docker](https://docs.docker.com/get-started/get-docker/), which runs the database.

1. In the project folder, copy the example settings:

   ```powershell
   Copy-Item .env.example .env
   ```

2. Go to the back end, install its packages, and turn on the Git hooks:

   ```powershell
   cd backend
   uv sync
   uv run pre-commit install
   ```

   The hooks check every commit and push, so a private file or a style problem is caught before it leaves your computer.

3. Start the database and create its tables:

   ```powershell
   docker compose up --detach --wait
   uv run --env-file ../.env alembic upgrade head
   ```

4. Start the back end:

   ```powershell
   uv run --env-file ../.env uvicorn app.main:app --reload
   ```

5. In a second terminal, go to the project folder, install the front end packages, and start the page:

   ```powershell
   cd frontend
   npm ci
   npm run dev
   ```

6. Open http://localhost:5173. The page shows "ok" when it can reach the back end.

7. Run the back end checks from `backend`. The tests use their own database, so they never touch your data:

   ```powershell
   uv run ruff check .
   uv run ruff format --check .
   uv run mypy .
   uv run pytest
   ```

8. Run the front end checks from `frontend`:

   ```powershell
   npm run lint
   npm run format:check
   npm run types
   npm test
   npm run build
   ```

## Run it the way the live site does

In the project folder, build the image and start it with the database, then open http://localhost:10000:

```powershell
docker compose --profile live up --build --detach --wait
```

One image holds the page and the back end. To stop it:

```powershell
docker compose stop app
```

## Change the database

Tables only change through migrations, which are numbered files in `backend/migrations/versions`. Run these from `backend`:

1. Change the table class, such as `Project` in `app/projects.py`.
2. Let Alembic write a draft, using the next number:

   ```powershell
   uv run --env-file ../.env alembic revision --autogenerate --rev-id 0002 --message "Say what changes"
   ```

3. Read every line of the draft and fix it. Only add things, because an older version of the app must still work after a rollback.
4. Update your own database, then run the tests:

   ```powershell
   uv run --env-file ../.env alembic upgrade head
   uv run pytest
   ```

## Deploy and roll back

Render reads its settings from [render.yaml](render.yaml). When a pull request is merged and CI passes on `main`, Render builds the image and deploys it. The new version updates the database before it starts. If that or the health check fails, the old version stays up.

To go back to an earlier version:

1. In the Render dashboard, open the service and go to **Deploys**.
2. Find the last good deploy, click **Rollback**, and confirm.
3. Fix the problem in a pull request.
4. Before you merge it, turn **Auto-Deploy** back on in **Settings**. A rollback turns it off, so the fix wouldn't go out.

A rollback doesn't change the database. The free plan keeps old versions for 7 days.

The free database expires 30 days after it was created and has no backups, so it only holds made-up data.

## Project documents

- [INTENT.md](INTENT.md): what we're building and why
- [PLAN.md](PLAN.md): the build steps, in order
- [STANDARDS.md](STANDARDS.md): what production quality means here
- [DECISIONS.md](DECISIONS.md): why I made the main choices
- [CLAUDE.md](CLAUDE.md): working rules for Claude Code

The full customer scenario is kept out of this repo so students can't read the answers.
