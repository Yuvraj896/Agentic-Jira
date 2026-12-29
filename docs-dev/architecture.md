# Architecture

The backend is a FastAPI service without a database. Jira holds all data, and each request reads it live with the connected user's own token.

```mermaid
flowchart LR
    UI[UI, separate project] --> main[backend/main.py]
    subgraph api[backend/api]
        session
        tickets
    end
    main --> session & tickets
    session -->|check token| jira[backend/jira]
    tickets -->|1. question| OpenAI
    tickets -->|2. JQL| jira
    jira -->|user's token| Jira[Jira Data Center]
```

## Where the API is defined

`backend/main.py` lists every group of endpoints. Each group is one folder in `backend/api/`:

| File         | Holds                                                                   |
| ------------ | ----------------------------------------------------------------------- |
| `router.py`  | The endpoints: path, input, output. No logic beyond HTTP                |
| `models.py`  | The request and response the UI sees                                    |
| `service.py` | The work behind the endpoints                                           |

| Group      | Endpoints      | Extra file                                      |
| ---------- | -------------- | ----------------------------------------------- |
| `session/` | `/api/session` | `store.py`: tokens in memory. It has no service |
| `tickets/` | `/api/tickets` | `prompt.py`: what OpenAI is told about our Jira |

`backend/api/dependencies.py` gives endpoints what they share: the settings, the session and a Jira client for the connected user.

`backend/jira/` is the only code that knows Jira: `client.py` sends requests, `models.py` reads the answers, and `fields.py` names the custom fields.

Two rules keep this simple, and `tests/test_architecture.py` checks them: groups do not import each other, and `jira` does not import `api`. [Module design](../.agents/skills/python-backend/references/module-design.md) explains how to add to it.

## What happens on a request

**Connect.** The token is checked with Jira and kept in memory. The browser gets a random session ID in an `HttpOnly` cookie. Sessions end on disconnect, after eight idle hours, or when the server restarts.

**Ask a question.** OpenAI receives the question and a guide to our Jira fields, and returns JQL. We run it in Jira with the user's token and return the tickets with the JQL. OpenAI takes no part in connecting to Jira and never sees Jira data.

**Search.** The same without OpenAI: the user's own JQL goes straight to Jira.

At most 1,000 tickets are returned; `total` says how many match.

**Failures.** The code that finds a problem raises `HTTPException` with a message for the user. Nothing catches it on the way.

## Tests and checks

| Suite                                          | What it proves                              | Runs                     |
| ---------------------------------------------- | ------------------------------------------- | ------------------------ |
| `tests/`                                       | Our logic, with plain values and no network | On every commit and in CI |
| [`tests_backend/`](../tests_backend/AGENTS.md) | The running API with real Jira and OpenAI   | By hand, before a PR     |
| [`tests_ui/`](../tests_ui/AGENTS.md)           | What a user sees, in a real browser         | Rules only; no tests yet |

`.pre-commit-config.yaml` lists the checks once. The commit hook, `make check` and CI all run that list. CI cannot run the live suites, because GitHub's runners cannot reach Jira.

The checks include our own code rules in `ast-grep/rules/`, each with examples in `ast-grep/rule-tests/`. A failing rule says what to do instead.

## Limits of this version

- Sessions live in one process, so run a single worker.
- It has no login of its own; anyone who can reach it can connect with a Jira token. Put it behind HTTPS with `COOKIE_SECURE=true` before sharing it.
- It returns tickets as Jira has them. Counting results, pass rates and grouping tests under their run wait until the UI's needs are known.
- OpenAI only writes JQL. Changing Jira tickets is planned for later.
