---
name: jira-data
description: "How Jira stores automation runs, test results, approval, teams and sprints. Use when writing JQL, reading a new Jira field, or editing the instructions in `prompt.py`."
---

# Jira Data

1. **Find the field** in the [data model](references/data-model.md). It records what was checked on live Jira.
   Done when you know the field, which issue type carries it, and when it is empty.
2. **When it is not listed**, ask the user for an example ticket or for permission to look at live Jira. Do not guess an ID or a value format. Use read-only requests, and enter the token at a hidden prompt, never in a file, command or chat.
   Done when a real ticket confirms the format, including how an empty value looks.
3. **Add it in one path:**
   1. the ID in `backend/jira/fields.py`, the only module that names custom fields
   2. our name for it in `JiraTicket` in `backend/jira/models.py`, with the path to its value; the client then requests the field automatically
   3. an invented example of the format in `tests/jira/test_models.py`
   4. the field in `docs-dev/api.md`, because the UI receives it
4. **When users should be able to ask about it**, describe it in `backend/api/tickets/prompt.py`.
5. Record what you learned in the data model, with the date.
   Done when the next person does not have to look it up again.
