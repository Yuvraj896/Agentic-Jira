"""What endpoints can ask for: the settings, the session, or a connected Jira client."""

from collections.abc import AsyncIterator
from contextlib import aclosing
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, Request

from backend.api.session.store import JiraSession, SessionStore
from backend.config import Settings, get_settings
from backend.jira.client import JiraClient

SESSION_COOKIE = "jira_session"

SettingsDep = Annotated[Settings, Depends(get_settings)]
SessionCookie = Annotated[str | None, Cookie(alias=SESSION_COOKIE)]


def get_session_store(request: Request) -> SessionStore:
    sessions: SessionStore = request.app.state.sessions
    return sessions


SessionStoreDep = Annotated[SessionStore, Depends(get_session_store)]


def get_current_session(
    sessions: SessionStoreDep, session_id: SessionCookie = None
) -> JiraSession:
    session = sessions.get(session_id or "")
    if session is None:
        raise HTTPException(401, "Connect to Jira first.")
    return session


CurrentSessionDep = Annotated[JiraSession, Depends(get_current_session)]


async def get_jira_client(
    settings: SettingsDep, session: CurrentSessionDep
) -> AsyncIterator[JiraClient]:
    async with aclosing(JiraClient(settings, session.pat)) as jira:
        yield jira


JiraClientDep = Annotated[JiraClient, Depends(get_jira_client)]
