# Jira QA Dashboard

API for the QA Automation Report on live Jira data. A user connects with their own Jira token, asks a question or writes JQL, and gets the matching tickets. It works for any team: the JQL decides what is shown.

This file is for everyone who changes this repository, people and AI agents. Follow it before your own habits.

## Before you change anything

1. **Read what is there.** Find the closest existing code and its tests, and the skill below that covers the task.
2. **Keep the same shape.** A new endpoint looks like `backend/api/tickets/`; a new test looks like its neighbors. Use the existing names, folders and libraries. When you need a different structure, ask first and say why.
3. **Do only what was asked,** in the simplest way.
4. **Finish with `make check`,** and update the docs the change makes wrong.

## Understand the system

- **Architecture:** Read the [architecture](docs-dev/architecture.md) for where the API is defined, the code layout and the request flow.
- **API:** Read the [API contract](docs-dev/api.md) before changing a request or response. The UI is developed separately and depends on it.
- **Jira data:** Follow [Jira data](.agents/skills/jira-data/SKILL.md) for how runs, results, approval, teams and sprints are stored in Jira.

## Build and change it

- **Environment:** Use the [README](README.md) to set up and run the API. `./run.sh` only starts the app. Every other task is a `make` command; add one to the [Makefile](Makefile) rather than a new script.
- **Python implementation:** Follow [Python backend](.agents/skills/python-backend/SKILL.md), including its [module design](.agents/skills/python-backend/references/module-design.md) rules.
- **Test design:** Follow [Python tests](.agents/skills/python-tests/SKILL.md). Before working in `tests_backend/` or `tests_ui/`, read the [backend test rules](tests_backend/AGENTS.md) or [UI test rules](tests_ui/AGENTS.md).
- **Validation:** Follow [Python validation](.agents/skills/python-run-tests/SKILL.md) for `make check`, live tests and diagnosing failures.
- **Commits and PRs:** Follow [commit and PR](.agents/skills/commit-and-pr/SKILL.md) when the user asks for one.
- **Review:** Use [PR review](.agents/skills/pr-review/SKILL.md) for a PR or branch.

## Always

- **Jira is read-only.** Do not add a call that creates, edits, moves or comments on tickets unless the task explicitly asks for it.
- **Jira data never goes to OpenAI.** It receives the user's question and our instructions, nothing else. Ticket text can contain passwords.
- **Keep secrets and real data out** of code, logs, tests, docs and screenshots: Jira tokens, API keys, ticket text and names.
- **Keep it generic.** No code for one team or project. Teams come from the tickets.
- **Build deep modules.** Much behavior behind a small interface, logic separate from I/O. Prefer the simplest code that does the job.
- **Test with real things.** No mocks or fakes. Report a missing service as a blocker.
- **Do not get around a check.** No skipped test, `--no-verify`, `ast-grep-ignore` or `noqa` to make one pass. A real false alarm may be ignored on its line, with the reason.
