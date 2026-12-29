# FDE Simulator

A practice tool for people learning to be Forward Deployed Engineers (FDEs). Students run a discovery meeting with an AI customer, write the requirements, and get feedback based on what was said in the meeting.

## Status

In development. A bare web page checks that the back end is running, and the practice meeting isn't built yet.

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

You need [uv](https://docs.astral.sh/uv/getting-started/installation/), which also installs Python for you, and [Node.js](https://nodejs.org/) 26.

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

3. Start the back end:

   ```powershell
   uv run --env-file ../.env uvicorn app.main:app --reload
   ```

4. In a second terminal, go to the project folder, install the front end packages, and start the page:

   ```powershell
   cd frontend
   npm ci
   npm run dev
   ```

5. Open http://localhost:5173. The page shows "ok" when it can reach the back end.

6. Run the back end checks from `backend`:

   ```powershell
   uv run ruff check .
   uv run ruff format --check .
   uv run mypy .
   uv run pytest
   ```

7. Run the front end checks from `frontend`:

   ```powershell
   npm run lint
   npm run format:check
   npm run types
   npm test
   npm run build
   ```

## Project documents

- [INTENT.md](INTENT.md): what we're building and why
- [PLAN.md](PLAN.md): the build steps, in order
- [STANDARDS.md](STANDARDS.md): what production quality means here
- [DECISIONS.md](DECISIONS.md): why I made the main choices
- [CLAUDE.md](CLAUDE.md): working rules for Claude Code

The full customer scenario is kept out of this repo so students can't read the answers.
