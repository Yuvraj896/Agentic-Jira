from pydantic import SecretStr

from backend.api.session.store import SessionStore
from backend.jira.models import JiraUser

DANA = JiraUser(name="dana", displayName="Dana Levi")


class Clock:
    now_s = 1000.0

    def __call__(self) -> float:
        return self.now_s


def test_session_expires_after_idle_time() -> None:
    clock = Clock()
    store = SessionStore(ttl_seconds=60, clock=clock)
    session_id = store.create(SecretStr("pat"), DANA)

    clock.now_s += 60

    assert store.get(session_id) is None


def test_using_session_restarts_idle_time() -> None:
    clock = Clock()
    store = SessionStore(ttl_seconds=60, clock=clock)
    session_id = store.create(SecretStr("pat"), DANA)

    clock.now_s += 59
    assert store.get(session_id) is not None
    clock.now_s += 59

    assert store.get(session_id) is not None


def test_sessions_of_two_users_stay_separate() -> None:
    store = SessionStore(ttl_seconds=60)
    first = store.create(SecretStr("pat-1"), DANA)
    second = store.create(SecretStr("pat-2"), DANA)

    store.delete(first)

    session = store.get(second)
    assert store.get(first) is None
    assert session is not None
    assert session.pat.get_secret_value() == "pat-2"


def test_printing_session_hides_pat() -> None:
    store = SessionStore(ttl_seconds=60)
    session = store.get(store.create(SecretStr("secret-pat"), DANA))

    assert "secret-pat" not in repr(session)
