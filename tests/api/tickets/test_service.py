import asyncio

import openai
import pytest
from fastapi import HTTPException
from httpx2 import Request, Response
from pydantic import SecretStr

from backend.api.tickets.service import explain_openai_failure, write_jql
from backend.config import Settings

REQUEST = Request("POST", "https://openai.example.test/responses")


def test_missing_openai_key_is_reported() -> None:
    settings = Settings(
        _env_file=None,
        jira_base_url="https://jira.example.test",
        openai_api_key=SecretStr(""),
    )

    with pytest.raises(HTTPException) as error:
        asyncio.run(write_jql("open bugs", settings))

    assert error.value.status_code == 503
    assert "OPENAI_API_KEY" in error.value.detail


@pytest.mark.parametrize(
    ("failure", "status_code"),
    [
        # Not 401: the browser would treat that as a lost Jira session.
        (
            openai.AuthenticationError(
                "bad key", response=Response(401, request=REQUEST), body=None
            ),
            503,
        ),
        (
            openai.RateLimitError(
                "slow down", response=Response(429, request=REQUEST), body=None
            ),
            429,
        ),
        (
            openai.NotFoundError(
                "no such model", response=Response(404, request=REQUEST), body=None
            ),
            502,
        ),
        (openai.APITimeoutError(REQUEST), 502),
    ],
)
def test_openai_failure_becomes_an_error(
    failure: openai.OpenAIError, status_code: int
) -> None:
    assert explain_openai_failure(failure).status_code == status_code
