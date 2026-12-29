# Review Gates

Check these on every change. Breaking one is a high finding.

- **Jira stays read-only,** unless the task explicitly added writing.
- **Nothing from Jira reaches OpenAI.** `write_jql` in `backend/api/tickets/service.py` holds everything it is sent; follow each argument back.
- **The API contract holds.** Models and `docs-dev/api.md` agree. A renamed or removed field is called out for the UI owner.
- **A new endpoint is complete:** documented in `docs-dev/api.md`, tested in `tests_backend/`, and closed to users without a session.
- **Nothing is cut silently.** A new limit is visible in the response.
- **No team-specific code,** such as a fixed project key in the logic.
- **Tests would fail.** For each new branch, name the test that fails when it breaks. Without one, the branch is untested.
- **Tests use real things.** No mocks or fakes, and `tests_backend/` only speaks HTTP.
- **Live tests were run,** or the PR says why not.
- **No check was got around:** no weakened code rule or skipped test. Each ignored line gives a reason that holds.
- **No secrets or real data** in code, tests, docs or the PR text.
