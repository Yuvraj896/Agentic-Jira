---
name: python-backend
description: "Python implementation: add or change backend endpoints, Jira access or the question-to-JQL step, or decide how to split modules. For test design use python-tests; for running checks use python-run-tests."
---

# Python Implementation

## Workflow

1. **Neighbor-first:** read the closest implementation, its callers and its tests.
   Done when you know which file owns the change. The table below decides.
2. **Design:** follow [module design](references/module-design.md). Extend a module that already owns the knowledge before adding a new one.
   Done when each added module, function or option serves a concrete requirement and the simpler alternative has been considered.
3. **Write** following the [Python style](references/python-style.md) and [security rules](references/security.md). When the change reads a Jira field, follow the `jira-data` skill first.
4. **Contracts:** update models, callers and tests together. When a request or response changes, update `docs-dev/api.md` in the same change and tell the user, because the UI depends on it.
   Done when names, units and behavior agree everywhere.
5. Update docstrings and comments whose behavior changed.
6. Write tests with `python-tests` and run checks with `python-run-tests`.
   Done when `make check` passes and anything unverified is reported.

## Where code goes

| Change                                          | File                              |
| ----------------------------------------------- | --------------------------------- |
| Path, input, cookies, status of an endpoint     | `backend/api/<group>/router.py`   |
| Fields the UI sends or receives                 | `backend/api/<group>/models.py`   |
| What an endpoint does                           | `backend/api/<group>/service.py`  |
| What OpenAI is told                             | `backend/api/tickets/prompt.py`   |
| Session, settings or Jira client for endpoints  | `backend/api/dependencies.py`     |
| Jira calls, custom fields, parsing              | `backend/jira/`                   |

Groups do not import each other, and `jira` does not import `api`.

## Adding an endpoint

Follow `backend/api/tickets/`.

1. Choose the group. Add `backend/api/<group>/` only when no group fits, and list its router in `backend/main.py`.
2. Define the request and response in `models.py`.
3. Do the work in `service.py`, such as `find_tickets(jql, jira)`. Keep anything that calculates in its own function that takes plain values.
4. Add the endpoint in `router.py`. It takes the input, calls the service and returns its model. Ask for `JiraClientDep` to get the connected user's Jira client; it also answers 401 when there is no session.
5. Document it in `docs-dev/api.md`. `tests/test_api_docs.py` fails until you do.
6. Test the logic in `tests/` and the endpoint in `tests_backend/`. Add it to `test_jira_data_requires_session`.
