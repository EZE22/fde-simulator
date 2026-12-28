# Plan: Release 1, Requirements

## Stack
- Back end: Python with FastAPI
- Front end: React with TypeScript
- Database: PostgreSQL with migrations
- AI: Claude API with tool use, in our own agent loop
- Sign-in: Firebase Authentication with email and password, plus an invite list
- Hosting: Render, using Docker
- CI: GitHub Actions
- Work tracking: Linear, with one issue per step

## Part 1: Foundation
1. Create the project folder, link it to the chat, and open it in Cursor. Add INTENT.md, PLAN.md, CLAUDE.md, STANDARDS.md, README.md, and private_scenario.md.
   - Test: all six files show in Cursor and open with the right content
2. Turn the folder into a GitHub repo and create the Linear issues. Commit .gitignore and README.md to main first, then add the other public files, .env.example, and CHANGELOG.md in the first pull request.
   - Test: git status doesn't show .env or private_scenario.md
3. Build a health check in Python with settings validated at startup. Add GitHub Actions for lint, type checks, tests, and dependency checks. Turn on GitHub branch protection and make those checks required.
   - Test: /health returns "ok", a missing setting gives a clear error, and a failing test blocks the merge
4. Add the guards: Claude Code hooks, a Git pre-commit hook that blocks private files and runs lint and type checks, and a Git pre-push hook that blocks pushes to main. Add the verification skill, which checks STANDARDS.md.
   - Test: each guard blocks a real attempt to push to main or commit a private file
5. Build a bare React page that calls the health check, and add front end checks to CI
   - Test: the page shows "ok"
6. Add Docker and deploy the page to Render
   - Test: the live link shows "ok", and a rollback works

## Part 2: Accounts and scenario
7. Add the database and first migration
   - Test: a saved project can be read back
8. Add sign-in, the invite list, and student and trainer roles
   - Test: an uninvited person is refused, and a student can't open a trainer page
9. Show Dana's brief
   - Test: the response contains none of the 11 hidden facts

## Part 3: Discovery meeting
10. Build the chat screen with a fake Dana and a saved history
    - Test: a refresh keeps the conversation
11. Add the timer and the limits on sessions, messages, and cost
    - Test: the message after the limit is refused
12. Write Dana's evals, then connect Claude as Dana
    - Test: good questions earn facts, and injection attempts earn none
13. Add the tool that records each fact Dana shares
    - Test: the right fact is saved with the right message, and an invalid tool argument is rejected

## Part 4: Document and score
14. Build the requirements document form
    - Test: an incomplete document can't be submitted
15. Add Dana's review and sign-off
    - Test: a document that misses the real problem isn't signed off
16. Build the score math, then the coach agent
    - Test: 8 of 11 facts scores 73%, every quote exists in the meeting, and a coach failure keeps the meeting saved
17. Compare the coach with the trainer's own scores on about 20 practice meetings
    - Test: they match on at least 90% of facts

## Part 5: Launch
18. Build the trainer view
    - Test: class totals match a hand count
19. Add cost tracking, alerts, and database backups, and review the logs
    - Test: one session can be traced from start to finish, and a backup can be restored
20. Finish the README and runbook, then pilot with 2 or 3 students
    - Test: a new student finishes a session without help

## Deadline to watch
Move to paid hosting and a paid database before the pilot, or before day 30 of the free database, whichever comes first.