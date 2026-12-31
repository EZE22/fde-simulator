---
name: check-standards
description: Check this branch against STANDARDS.md and report what passes, what fails, and what does not apply yet. Use before opening a pull request, or when asked if the work is ready.
---

Check this branch against STANDARDS.md. Report what you find, and do not change any files.

1. Read STANDARDS.md and the current step in PLAN.md.
2. Run `git diff origin/main...HEAD` to see what changed.
3. Run the same checks as every job in .github/workflows/ci.yml, each from its own folder, and keep the output.
4. From backend/, run `uv run python -m guards.check_leaks` to look for hidden facts. Report only the places it prints. Never open private_scenario.md or private_phrases.txt. The script misses facts that were reworded, so ask the person to look for those, and list them as not checked.
5. Give every line in STANDARDS.md one result:
   - Pass: name the file, line, or output that proves it.
   - Fail: say what is missing and where.
   - Not yet: name the PLAN.md step that adds it.
6. Show the failures first, then the rest in a table. End with "Ready" or "Not ready".

Never mark a line as passed without proof. If you could not check something, say so.
