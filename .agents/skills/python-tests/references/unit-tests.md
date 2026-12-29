# Unit Tests

`tests/` mirrors `backend/`: code in `backend/jira/models.py` is tested in `tests/jira/test_models.py`.

- **Test through a function others use,** such as `read_response`. Test a helper on its own only when its caller cannot reach a case. The inside can then change freely.
- **Give plain values.** Build a `JiraTicket`, `httpx.Response(429)` or a dictionary with Jira's JSON. A real value object is not a mock.
- **Show only what matters.** `ticket` in `tests/jira_examples.py` fills in the rest.
- **Pass time in** instead of sleeping, as `tests/api/session/test_store.py` does.
- **Invent all data:** names, keys and `example.test` addresses. Never copy a real ticket, person, host or token, not even a shortened one.

When Jira sends a shape we did not expect, confirm it with the `jira-data` skill, then add an invented example of that shape here.
