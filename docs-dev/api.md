# API Contract

The UI depends on this page. Change it together with the code. While the API runs, <http://localhost:8000/docs> lists every field and lets you try requests.

| Method   | Path                  | Body                    | Returns                                      |
| -------- | --------------------- | ----------------------- | -------------------------------------------- |
| `POST`   | `/api/session`        | `{ "pat": "..." }`      | `{ "user": { "username", "display_name" } }` |
| `GET`    | `/api/session`        |                         | The same, or 401 when not connected          |
| `DELETE` | `/api/session`        |                         | 204                                          |
| `POST`   | `/api/tickets/ask`    | `{ "question": "..." }` | Tickets, below                               |
| `POST`   | `/api/tickets/search` | `{ "jql": "..." }`      | Tickets, below                               |
| `GET`    | `/api/health`         |                         | `{ "ok": true }`                             |

## Typical flow

1. Call `GET /api/session` when the page loads. On 401, show the connect form.
2. Send the user's question to `/api/tickets/ask` and fill the page from the response.
3. Show the returned `jql`. When the user edits it, send it to `/api/tickets/search`.
4. To open a run, search for its tests: `parent = AUT-1 AND issuetype = "Auto Test"`.

## Calling it from the browser

The session is a cookie, so every request needs `credentials: 'include'`:

```js
const response = await fetch('http://localhost:8000/api/tickets/search', {
  method: 'POST',
  credentials: 'include',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ jql }),
});
```

- Open the UI on `localhost`, not `127.0.0.1`, when calling `localhost:8000`. The browser treats them as different sites and drops the cookie.
- The UI may run on port 5173. For another address, add it to `CORS_ORIGINS` in `.env`.

## Tickets response

```json
{
  "jql": "parent = AUT-1",
  "total": 1,
  "tickets": [
    {
      "key": "AUT-2",
      "url": "https://jira.example.test/browse/AUT-2",
      "title": "Title of AUT-2",
      "type": "Auto Test",
      "status": "Open",
      "project": "AUT",
      "assignee": null,
      "sprint": { "id": 7, "name": "SPR#7" },
      "created_ms": 1767323045000,
      "parent_key": "AUT-1",
      "approved": false,
      "batch_names": null,
      "test_result": "PASS",
      "original_key": "SAM-10",
      "report_url": "https://ci.example.test/report/2"
    }
  ]
}
```

- Every ticket has the same fields. Fields that do not apply, or are empty in Jira, are `null`.
- **A run** (`type` is `Auto Process`) is the parent ticket. It has `approved` and `batch_names`.
- **A test** (`type` is `Auto Test`) has `test_result`, `original_key`, `report_url`, and its run in `parent_key`. Its approval is on the run.
- `test_result` is `PASS`, `FAIL` or `SKIPPED`, and `null` until the test finishes. Do not use `status` for tests; it is always `Open`.
- A test's team is the project in `original_key`: `SAM-10` belongs to SAM.
- `total` is how many tickets match in Jira. At most 1,000 are returned, so tell the user when `total` is higher.

## Errors

`{ "detail": "..." }` holds a message to show the user. Only for 422 is it a list of invalid fields.

| Status     | Meaning                                                              |
| ---------- | -------------------------------------------------------------------- |
| 400        | Invalid JQL or token format, or a question that does not ask for tickets |
| 401        | Not connected, or Jira rejected the token: show the connect form     |
| 403        | The Jira user may not do this                                        |
| 422        | A field is missing, blank or too long                                |
| 429        | Jira or OpenAI is limiting requests                                  |
| 502, 504   | Jira or OpenAI could not be reached, failed or was too slow          |
| 503        | OpenAI is not set up; `/api/tickets/search` still works         |
