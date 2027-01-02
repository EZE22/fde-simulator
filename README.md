# FDE Simulator

A practice tool for people learning to be Forward Deployed Engineers (FDEs). Students run a discovery meeting with an AI customer, write the requirements, and get feedback based on what was said in the meeting.

## Status

In development. The live site is https://fde-simulator.onrender.com. Invited people can sign in, students can read the customer's brief, and trainers can manage the invite list. The practice meeting isn't built yet.

The site sleeps when nobody is using it, so the first visit can take about a minute.

## How release 1 works

1. The student meets Dana, who manages customer service at a fictional online furniture store and asks for a chatbot.
2. The student interviews Dana in a timed text chat.
3. The student writes a requirements document, and Dana reviews it.
4. A coach scores the work, using quotes from the meeting as evidence.
5. The trainer sees what the class missed.

All customers and data are fictional.

## Stack

- Back end: Python with FastAPI
- Front end: React with TypeScript
- Database: PostgreSQL
- Sign-in: Firebase Authentication
- Hosting: Render, using Docker
- Planned: Claude API, for the customer and the coach

## Setup, run, and test

You need [uv](https://docs.astral.sh/uv/getting-started/installation/), which also installs Python for you, [Node.js](https://nodejs.org/) 26, and [Docker](https://docs.docker.com/get-started/get-docker/), which runs the database.

1. In the project folder, copy the example settings:

   ```powershell
   Copy-Item .env.example .env
   ```

   In `.env`, change `FIRST_TRAINER_EMAIL` to the email you'll sign in with.

2. Go to the back end, install its packages, and turn on the Git hooks:

   ```powershell
   cd backend
   uv sync
   uv run pre-commit install
   ```

   The hooks check every commit and push, so a private file or a style problem is caught before it leaves your computer.

3. Start the database, create its tables, load the made-up sample customer, and add the first trainer to the invite list:

   ```powershell
   docker compose up --detach --wait
   uv run --env-file ../.env python -m app.migrate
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

6. Open http://localhost:5173 and sign in. You need a Firebase account first, as described in [Invite someone](#invite-someone).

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

## Invite someone

Nobody can create their own account. Each person needs two things, in either order:

- **An account:** in the [Firebase console](https://console.firebase.google.com/project/fde-simulator/authentication/users), click **Add user** and enter their email and a long random password. They click **Reset password** on the sign-in page to choose their own.
- **An invite:** on the trainer page, add their email and role. The first trainer doesn't need this step.

To remove someone, remove them on the trainer page first, which blocks them right away. Then delete their account in the Firebase console.

Two settings in the Firebase console keep this safe. They're under **Authentication**, **Settings**, **User actions**:

- **Enable create (sign-up)** must be off, or anyone could make an account with someone else's email.
- **Email enumeration protection** must be on, or someone could change their email to an invited person's.

## The customer scenario

The customer's brief and the hidden facts come from one private JSON file, which the app loads into the database each time it starts. `SCENARIO_FILE` holds its path. On your computer, that's the made-up [sample](backend/sample_scenario.json).

To make the real one:

1. In the project folder, create `private_scenario.json`. Git ignores it, and the hooks block it. Copy the layout of the sample:

   ```json
   {
     "brief": {
       "customer_name": "Sam Rivera",
       "job_title": "Owner",
       "company": "Sam's Bikes",
       "about_business": "What the company does.",
       "request": "What the customer asks for, without quote marks around it."
     },
     "facts": [
       { "key": "fact-01", "text": "One hidden fact." },
       { "key": "fact-02", "text": "Another hidden fact." }
     ]
   }
   ```

   Students see everything in `brief`, so keep hidden facts out of it. Keys must look like `fact-01`. Keep a fact's key when you reword it, and never give an old key to a new fact.

2. From `backend`, check it. This prints `OK` or which field is wrong, but never the text:

   ```powershell
   uv run python -m app.scenario_file ../private_scenario.json
   ```

3. In the Render dashboard, open the service, go to **Environment**, and add a **Secret File** named `private_scenario.json` with the same contents. Do this before you deploy, because the app won't start without it.

To change the customer later, edit the file, check it, update it on Render, and deploy again. The tables always match the file, so a fact you remove from the file is also deleted from the database.

Keep a private backup of this file, because it isn't in the repo.

## Run it the way the live site does

In the project folder, build the image and start it with the database and the sample customer, then open http://localhost:10000:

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
   uv run --env-file ../.env alembic revision --autogenerate --rev-id 0004 --message "Say what changes"
   ```

3. Read every line of the draft and fix it. Only add things, because an older version of the app must still work after a rollback.
4. Update your own database, then run the tests:

   ```powershell
   uv run --env-file ../.env alembic upgrade head
   uv run pytest
   ```

## Deploy and roll back

Render reads its settings from [render.yaml](render.yaml). When a pull request is merged and CI passes on `main`, Render builds the image and deploys it. The new version checks the scenario file and updates the database before it starts. If any of that or the health check fails, the old version stays up.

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
