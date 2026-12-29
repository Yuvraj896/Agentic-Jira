import logging

import httpx
from fastapi import HTTPException
from pydantic import BaseModel, SecretStr, ValidationError

from backend.config import Settings
from backend.jira.models import REQUESTED_FIELDS, JiraSearchResult, JiraUser

logger = logging.getLogger(__name__)

PAGE_SIZE = 500


class JiraClient:
    """Reads Jira Data Center as the user who owns the token. Close it with `aclose`.

    Every failure becomes an `HTTPException` whose message can be shown to the user.
    """

    def __init__(self, settings: Settings, pat: SecretStr) -> None:
        self._base_url = settings.jira_base_url
        self._http = httpx.AsyncClient(
            base_url=f"{settings.jira_base_url}/rest/api/2",
            headers={"Authorization": f"Bearer {pat.get_secret_value()}"},
            verify=settings.jira_verify_ssl,
            timeout=settings.jira_timeout_seconds,
        )

    async def aclose(self) -> None:
        await self._http.aclose()

    async def get_current_user(self) -> JiraUser:
        request = self._http.build_request("GET", "/myself")
        return await self._send(request, JiraUser)

    async def search(self, jql: str, limit: int) -> JiraSearchResult:
        """Run JQL and return at most `limit` tickets, in Jira's order."""
        result = JiraSearchResult(issues=[], total=0)
        while True:
            request = self._http.build_request(
                "POST",
                "/search",
                json={
                    "jql": jql,
                    "startAt": len(result.tickets),
                    "maxResults": min(PAGE_SIZE, limit - len(result.tickets)),
                    "fields": REQUESTED_FIELDS,
                },
            )
            page = await self._send(request, JiraSearchResult)
            for ticket in page.tickets:
                ticket.url = f"{self._base_url}/browse/{ticket.key}"
            result.tickets += page.tickets
            result.total = page.total
            if not page.tickets or len(result.tickets) >= min(page.total, limit):
                return result

    async def _send[T: BaseModel](self, request: httpx.Request, shape: type[T]) -> T:
        try:
            response = await self._http.send(request)
        except httpx.TimeoutException as exc:
            raise HTTPException(504, "Jira took too long to respond.") from exc
        except httpx.HTTPError as exc:
            raise HTTPException(
                502, "Could not reach Jira. Check the network or VPN."
            ) from exc
        return read_response(response, shape)


def read_response[T: BaseModel](response: httpx.Response, shape: type[T]) -> T:
    """Return Jira's answer as `shape`, or raise the error the user should see."""
    match response.status_code:
        case 400:
            raise HTTPException(
                400, f"Jira rejected the query. {read_error_messages(response)}"
            )
        case 401:
            raise HTTPException(401, "Jira rejected the access token. Connect again.")
        case 403:
            raise HTTPException(403, "Your Jira user is not allowed to do this.")
        case 429:
            raise HTTPException(429, "Jira is limiting requests. Try again shortly.")
        case status if response.is_error:
            raise HTTPException(502, f"Jira failed to answer (HTTP {status}).")
    try:
        return shape.model_validate_json(response.content)
    except ValidationError as exc:
        # Leave the input out of the log: it holds ticket text.
        details = exc.errors(include_input=False, include_url=False)
        logger.warning("Unexpected Jira response: %s", details)
        raise HTTPException(502, "Jira returned data in an unexpected format.") from exc


def read_error_messages(response: httpx.Response) -> str:
    """Return Jira's own explanation, for example which JQL field does not exist."""
    try:
        return " ".join(response.json()["errorMessages"])
    except (ValueError, KeyError, TypeError):
        return ""
