from contextlib import aclosing

from fastapi import APIRouter, HTTPException, Response
from pydantic import SecretStr

from backend.api.dependencies import (
    SESSION_COOKIE,
    CurrentSessionDep,
    SessionCookie,
    SessionStoreDep,
    SettingsDep,
)
from backend.api.session.models import SessionRequest, SessionResponse
from backend.jira.client import JiraClient

router = APIRouter()


@router.post("")
async def create_session(
    body: SessionRequest,
    response: Response,
    sessions: SessionStoreDep,
    settings: SettingsDep,
) -> SessionResponse:
    """Check the token with Jira and start a session held in an HttpOnly cookie."""
    token = body.pat.get_secret_value().strip()
    # Checked here, not in the model: FastAPI repeats invalid input in its error.
    if not token or not token.isascii() or not token.isprintable():
        raise HTTPException(400, "Enter a valid Jira personal access token.")
    pat = SecretStr(token)
    async with aclosing(JiraClient(settings, pat)) as jira:
        user = await jira.get_current_user()
    response.set_cookie(
        key=SESSION_COOKIE,
        value=sessions.create(pat, user),
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
    )
    return SessionResponse(user=user)


@router.get("")
def read_session(session: CurrentSessionDep) -> SessionResponse:
    """Return who is connected, for example after a page reload."""
    return SessionResponse(user=session.user)


@router.delete("", status_code=204)
def delete_session(
    response: Response, sessions: SessionStoreDep, session_id: SessionCookie = None
) -> None:
    """Forget the token. Safe to call when not connected."""
    if session_id:
        sessions.delete(session_id)
    response.delete_cookie(SESSION_COOKIE)
