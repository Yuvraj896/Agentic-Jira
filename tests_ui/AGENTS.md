# UI Test Rules

Read this before adding tests in `tests_ui/`. The suite is empty until the UI is connected; its owner adds it.

These tests use a real browser with the real UI, API and Jira, and check what a user sees.

- **Test whole journeys:** connect, ask a question, read the results, disconnect. Numbers and edge cases are already covered in `tests/` and `tests_backend/`.
- **Act like a user.** Click, type and read the page. Do not call the API, import `backend` or change browser storage to set something up.
- **No mocked responses.** Do not intercept requests to return invented data.
- **Use page objects.** Put selectors and actions in `tests_ui/pages/`, one class per page, and keep assertions in the tests.
- **Find elements by role, label or text,** and otherwise by `data-testid`. Do not use CSS classes or positions.
- **Wait for a visible result.** Never sleep.
- **Real data changes.** Follow the same section in the [backend test rules](../tests_backend/AGENTS.md).
- **Take the Jira token from `JIRA_TEST_PAT`.** Turn off traces, videos and screenshots while it is typed, and never commit any: they show real tickets.

## Starting the suite

1. Use `pytest-playwright`, and add it to `requirements-dev.txt`.
2. Reuse `running_backend` from `tests_backend/conftest.py`, with `CORS_ORIGINS` set to the UI's address.
3. Add `tests_ui` to mypy's `files` in `pyproject.toml`, and a `test-ui` command to the `Makefile` like `test-backend`.
