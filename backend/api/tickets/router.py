from fastapi import APIRouter

from backend.api.dependencies import JiraClientDep, SettingsDep
from backend.api.tickets.models import (
    QuestionRequest,
    SearchRequest,
    TicketsResponse,
)
from backend.api.tickets.service import find_tickets, write_jql

router = APIRouter()


@router.post("/ask")
async def ask_for_tickets(
    body: QuestionRequest, jira: JiraClientDep, settings: SettingsDep
) -> TicketsResponse:
    """Turn a question into JQL and return the tickets it finds."""
    jql = await write_jql(body.question, settings)
    return await find_tickets(jql, jira)


@router.post("/search")
async def search_tickets(body: SearchRequest, jira: JiraClientDep) -> TicketsResponse:
    """Return the tickets that match JQL written by hand."""
    return await find_tickets(body.jql, jira)
