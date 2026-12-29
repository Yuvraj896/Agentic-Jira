import logging

import httpx
import pytest
from fastapi import HTTPException

from backend.jira.client import read_response
from backend.jira.models import JiraSearchResult, JiraUser
from tests.jira_examples import issue_json


def test_answer_is_read_in_the_requested_shape() -> None:
    response = httpx.Response(200, json={"name": "dlevi", "displayName": "Dana Levi"})

    user = read_response(response, JiraUser)

    assert user == JiraUser(name="dlevi", displayName="Dana Levi")


@pytest.mark.parametrize(
    ("response", "status_code"),
    [
        (httpx.Response(400, text="not json"), 400),
        (httpx.Response(401), 401),
        (httpx.Response(403), 403),
        (httpx.Response(429), 429),
        (httpx.Response(503), 502),
        (httpx.Response(200, text="<html>login</html>"), 502),
    ],
)
def test_unusable_answer_becomes_an_error(
    response: httpx.Response, status_code: int
) -> None:
    with pytest.raises(HTTPException) as error:
        read_response(response, JiraSearchResult)

    assert error.value.status_code == status_code


def test_rejected_query_shows_the_reasons_jira_gave() -> None:
    reasons = {"errorMessages": ["Field 'colour' does not exist.", "Check the query."]}

    with pytest.raises(HTTPException) as error:
        read_response(httpx.Response(400, json=reasons), JiraSearchResult)

    assert error.value.detail == (
        "Jira rejected the query. Field 'colour' does not exist. Check the query."
    )


def test_unexpected_answer_is_logged_without_ticket_text(
    caplog: pytest.LogCaptureFixture,
) -> None:
    issue = issue_json("SAM-1", {"summary": ["password hunter2"]})
    response = httpx.Response(200, json={"total": 1, "issues": [issue]})

    with caplog.at_level(logging.WARNING), pytest.raises(HTTPException):
        read_response(response, JiraSearchResult)

    assert "summary" in caplog.text
    assert "hunter2" not in caplog.text
