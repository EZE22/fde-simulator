# FDE Simulator

INTENT.md explains what we're building and why. PLAN.md lists the steps in order. STANDARDS.md defines production quality.

## Workflow
- Work on one PLAN.md step at a time, then stop and wait for approval.
- Create one branch per step, named like step-03-health-check.
- Put one change in each commit, and use conventional commits, such as feat: add health check.
- Open a pull request for every change instead of pushing to main. The only exception is step 2, when .gitignore and README.md go to main first to start the repo.
- Check the work against STANDARDS.md before opening a pull request.
- Show the test output before saying a step is done.

## Testing
- Write the test first, run it to see it fail, and commit it before the code. Include a typed, empty function if the test needs one to pass the type check.
- If a test seems wrong, ask before changing it.
- Use a fake Claude in tests instead of the real API.
- Run the evals after changing a prompt, model, or tool.

## Code
- Put Python in backend/, React in frontend/, and evals in evals/.
- Write comments that explain why. Explain what each line does in the chat instead.
- Name the conversation list history, not messages.
- Set max_turns on every agent loop.
- Validate model output and tool arguments against a schema before using them.
- Change the database with a migration, not by hand.

## Security
- Read API keys from environment variables, in backend/ only.
- Keep hidden facts in private_scenario.md, private_scenario.json, and the database, never in code, tests, logs, or Linear.
- Never open private_scenario.md, private_scenario.json, or private_phrases.txt. Run guards.check_leaks to look for leaked facts.
- Use the sample scenario, backend/sample_scenario.json, in tests.
- Send student text to Claude as a user message, never as part of the system prompt.
