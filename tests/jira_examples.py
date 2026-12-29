"""Invented tickets, written the way Jira sends them."""

from backend.jira.fields import SPRINT
from backend.jira.models import JiraTicket

type Json = dict[str, object]


def issue_json(key: str, fields: Json) -> Json:
    """Return a ticket as JSON. `fields` adds to or replaces the ordinary values."""
    ordinary: Json = {
        "summary": f"Title of {key}",
        "issuetype": {"name": "Bug"},
        "status": {"name": "Open"},
        "project": {"key": key.partition("-")[0]},
        "created": "2026-01-02T05:04:05.000+0200",
        "assignee": None,
        SPRINT: None,
    }
    return {"key": key, "fields": ordinary | fields}


def ticket(key: str, **fields: object) -> JiraTicket:
    return JiraTicket.model_validate(issue_json(key, fields))


def sprint_text(sprint_id: int, name: str) -> str:
    return (
        f"com.example.Sprint@1f2e[id={sprint_id},rapidViewId=99,state=CLOSED,"
        f"name={name},startDate=2026-01-01T00:00:00.000Z,sequence=1]"
    )
