# Python Style

Ruff and mypy enforce formatting, imports and typing; their settings are in `pyproject.toml`. Our own [code rules](code-rules.md) enforce more. This page covers what no tool checks. How to split code into modules is in [module design](module-design.md).

## Code

- Build only what the task requires. Do not add options, layers or fallbacks for cases nobody asked for.
- Do not add `__init__.py` files. The tools are configured for folders without them.
- Return early instead of nesting.
- Prefer a function to a class. Write a class for data, or for state that several methods share.
- Pass collaborators in as arguments. Do not read settings inside logic.

## Names

- Name a function with a verb and what it returns or does: `find_tickets`, `write_jql`, `read_web_link`. Avoid `handle`, `process`, `manage` and `do`.
- Use one word for one thing. `find_*` and `search` ask Jira, `get_*` returns something we already have, and `read_*` parses.
- Name a model after what it is: `JiraTicket`, `TicketsResponse`. Do not use `Data`, `Info`, `Payload` or `Manager`.
- Do not shorten words: `response`, not `resp`.

## Data

- Turn outside data into our own models where it enters: Jira JSON becomes `JiraTicket` in `backend/jira/models.py`, and nothing else sees Jira's shape.
- Add a model only when its fields differ from those of an existing one. Two models with the same fields are one model.
- Use Pydantic models with named fields rather than dictionaries or tuples in requests, responses and shared data.
- Use the real type, or `object` when it is truly unknown, instead of `Any`.
- Use `enum.StrEnum` for a closed set we control. Keep a value Jira controls as `str`, so a new option in Jira does not break the page.
- Name request models `*Request` and response models `*Response`.
- Use `None` for unknown. Do not turn a missing value into `0`, `""` or `"Unknown"`; the UI decides how to show it.
- API timestamps are UTC epoch milliseconds and end in `_ms`. Durations in seconds end in `_s` or `_seconds`.

## Errors

- Raise `HTTPException(status, message)` where the problem is found, with a message that tells the user what to do next. Endpoints do not catch it.
- Answer 401 only when the user must connect to Jira again. The UI treats 401 as signed out.
- Chain the cause with `from exc`. Keep its text out of the message, because it can hold ticket text.
- Never cut data silently. When a limit is reached, say so in the response, as `total` does.

## Text

- Write a docstring when the name does not already say it: a unit, a rule, or a reason.
- Put a field's meaning in a docstring below the field. It appears in the API docs at `/docs`.
- Comments explain why, not what.
