from fastapi import HTTPException
from openai import AsyncOpenAI, AuthenticationError, OpenAIError, RateLimitError
from pydantic import BaseModel, ValidationError

from backend.api.tickets.models import TicketsResponse
from backend.api.tickets.prompt import INSTRUCTIONS
from backend.config import Settings
from backend.jira.client import JiraClient

MAX_TICKETS = 1000


class JqlAnswer(BaseModel):
    """The shape OpenAI must answer in."""

    jql: str


async def find_tickets(jql: str, jira: JiraClient) -> TicketsResponse:
    found = await jira.search(jql, MAX_TICKETS)
    return TicketsResponse(jql=jql, total=found.total, tickets=found.tickets)


async def write_jql(question: str, settings: Settings) -> str:
    """Translate a question into JQL. OpenAI gets the question and nothing from Jira."""
    api_key = settings.openai_api_key.get_secret_value()
    if not api_key:
        raise HTTPException(
            503,
            "Questions need an OpenAI key. Set OPENAI_API_KEY and restart. "
            "Searching with JQL still works.",
        )
    try:
        async with AsyncOpenAI(
            api_key=api_key,
            base_url=settings.openai_base_url,
            timeout=settings.openai_timeout_seconds,
            max_retries=1,
        ) as openai:
            response = await openai.responses.parse(
                model=settings.openai_model,
                instructions=INSTRUCTIONS,
                input=question,
                text_format=JqlAnswer,
                store=False,
            )
    except (OpenAIError, ValidationError) as exc:
        raise explain_openai_failure(exc) from exc
    answer = response.output_parsed
    if answer is None or not answer.jql.strip():
        raise HTTPException(
            400, "That does not ask for tickets. Try “failed tests in this sprint”."
        )
    return answer.jql.strip()


def explain_openai_failure(failure: Exception) -> HTTPException:
    """Return the error the user should see."""
    if isinstance(failure, AuthenticationError):
        # Not 401: the browser would read it as a lost Jira session.
        return HTTPException(
            503, "OpenAI rejected OPENAI_API_KEY. It may be wrong or expired."
        )
    if isinstance(failure, RateLimitError):
        return HTTPException(429, "OpenAI's rate limit or quota was reached.")
    return HTTPException(
        502,
        "OpenAI failed to answer. Try again, or check that OPENAI_API_KEY can use "
        "OPENAI_MODEL.",
    )
