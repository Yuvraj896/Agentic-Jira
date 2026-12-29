from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

from backend.jira.models import JiraTicket


class QuestionRequest(BaseModel):
    question: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)
    ]


class SearchRequest(BaseModel):
    jql: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=5000)
    ]


class TicketsResponse(BaseModel):
    model_config = ConfigDict(use_attribute_docstrings=True)

    jql: str
    """The query that found these tickets."""
    total: int
    """How many tickets match in Jira. Only the first 1,000 are returned."""
    tickets: list[JiraTicket]
