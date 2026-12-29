# Backend Test Rules

Read this before adding or changing tests in `tests_backend/`.

These are black-box tests. They start the real API and use it as the UI does, with real Jira and real OpenAI.

## Boundary

- **Speak only HTTP** to the API. Do not import `backend`; `tests/test_architecture.py` rejects it. A test that needs a function belongs in `tests/`.
- **Do not call Jira or OpenAI directly,** not even to check a result. Ask the API a second question and compare.
- **Assert what a user of the API can see:** status, body, headers and cookies.
- **No mocks, fakes or stand-in servers.** Cause real failures instead: a refused token, a closed port, a wrong key.
- **Read only.** The token belongs to a person, and this is the production Jira.

## Real data changes

- Do not write ticket keys, people or counts from Jira into a test. Find a recent example with a query; `JiraTickets.example("PASS")` does this.
- Compare two answers that must agree. For example, a test found by its result is the same as one found by its key.
- Check that the example set is not empty before checking something about all of it.
- The model words its JQL differently each time. Check the tickets, not the JQL.

## Fixtures

| Fixture                | Gives                                                                  |
| ---------------------- | ---------------------------------------------------------------------- |
| `anonymous`            | A browser that is not connected                                        |
| `api`                  | A connected browser, shared by all tests; do not disconnect it         |
| `jira_tickets`         | `search(jql)`, `ask(question)` and recent examples                     |
| `running_backend(...)` | An extra API process with other settings, for failures                 |

A missing token fails the test: an untested API must not look tested. Add a test here only for something the unit tests cannot prove, because each one costs real requests.

Run them with `make test-backend`. Failures can print real tickets, so do not paste the output into a PR or chat.
