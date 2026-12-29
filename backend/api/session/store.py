import secrets
import time
from collections.abc import Callable
from dataclasses import dataclass

from pydantic import SecretStr

from backend.jira.models import JiraUser


@dataclass
class JiraSession:
    pat: SecretStr
    user: JiraUser
    last_seen_s: float


class SessionStore:
    """Keeps each user's token in process memory until they disconnect or go idle."""

    def __init__(
        self, ttl_seconds: int, clock: Callable[[], float] = time.monotonic
    ) -> None:
        self._ttl_seconds = ttl_seconds
        self._clock = clock
        self._sessions: dict[str, JiraSession] = {}

    def create(self, pat: SecretStr, user: JiraUser) -> str:
        """Start a session and return its ID."""
        self._remove_expired()
        session_id = secrets.token_urlsafe(32)
        self._sessions[session_id] = JiraSession(pat, user, self._clock())
        return session_id

    def get(self, session_id: str) -> JiraSession | None:
        """Return the session and restart its idle timer."""
        self._remove_expired()
        session = self._sessions.get(session_id)
        if session:
            session.last_seen_s = self._clock()
        return session

    def delete(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)

    def _remove_expired(self) -> None:
        oldest_allowed_s = self._clock() - self._ttl_seconds
        # Removed one by one: replacing the dictionary could lose a session that
        # another thread is adding.
        for session_id, session in list(self._sessions.items()):
            if session.last_seen_s <= oldest_allowed_s:
                self.delete(session_id)
