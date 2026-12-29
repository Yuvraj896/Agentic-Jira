import httpx
import pytest

from tests_backend.conftest import running_backend


def test_user_connects_reloads_and_disconnects(
    anonymous: httpx.Client, jira_pat: str
) -> None:
    connected = anonymous.post("/api/session", json={"pat": f" {jira_pat}\n"})
    assert connected.status_code == 200
    user = connected.json()["user"]
    assert user["username"]
    assert user["display_name"]

    # Scripts cannot read the session, and the token never comes back.
    cookie = connected.headers["set-cookie"]
    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie
    assert jira_pat not in cookie + connected.text

    # After a page reload the browser only has the cookie.
    assert anonymous.get("/api/session").json() == {"user": user}

    # Send the old cookie again: the server itself must have forgotten it.
    session_id = anonymous.cookies["jira_session"]
    assert anonymous.delete("/api/session").status_code == 204
    anonymous.cookies.set("jira_session", session_id)
    assert anonymous.get("/api/session").status_code == 401


def test_jira_refuses_unknown_token(anonymous: httpx.Client) -> None:
    response = anonymous.post("/api/session", json={"pat": "not-a-real-token"})

    assert response.status_code == 401
    assert "set-cookie" not in response.headers


@pytest.mark.parametrize("pat", ["", "  ", "two\nlines", "tökén"])
def test_malformed_token_is_refused_without_repeating_it(
    anonymous: httpx.Client, pat: str
) -> None:
    response = anonymous.post("/api/session", json={"pat": pat})

    assert response.status_code == 400
    assert response.json() == {"detail": "Enter a valid Jira personal access token."}


def test_disconnect_without_session_succeeds(anonymous: httpx.Client) -> None:
    assert anonymous.delete("/api/session").status_code == 204


@pytest.mark.parametrize(
    ("method", "path", "body"),
    [
        ("GET", "/api/session", None),
        ("POST", "/api/tickets/ask", {"question": "open bugs"}),
        ("POST", "/api/tickets/search", {"jql": "project = SAM"}),
    ],
)
def test_jira_data_requires_session(
    anonymous: httpx.Client, method: str, path: str, body: dict[str, str] | None
) -> None:
    assert anonymous.request(method, path, json=body).status_code == 401


def test_unreachable_jira_is_reported() -> None:
    # Port 9 is reserved for discarding data; nothing answers there.
    with running_backend(JIRA_BASE_URL="https://127.0.0.1:9") as url:
        response = httpx.post(f"{url}/api/session", json={"pat": "any-token"})

    assert response.status_code == 502
    assert "VPN" in response.json()["detail"]


def test_slow_jira_is_reported() -> None:
    with running_backend(JIRA_TIMEOUT_SECONDS="0.000001") as url:
        response = httpx.post(f"{url}/api/session", json={"pat": "any-token"})

    assert response.status_code == 504
