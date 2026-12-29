import os
import socket
import subprocess
import sys
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import httpx
import pytest

from tests_backend.jira_tickets import JiraTickets

ROOT = Path(__file__).resolve().parent.parent
STARTUP_TIMEOUT_S = 20
RESPONSE_TIMEOUT_S = 180


@contextmanager
def running_backend(**environment: str) -> Iterator[str]:
    """Run the real server and return its address. Settings come from `.env`."""
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    command = ["uvicorn", "backend.main:app", "--port", str(port)]
    process = subprocess.Popen(  # noqa: S603 - our own command
        [sys.executable, "-m", *command], cwd=ROOT, env=os.environ | environment
    )
    try:
        wait_until_ready(process, url)
        yield url
    finally:
        process.terminate()
        process.wait(timeout=STARTUP_TIMEOUT_S)


def wait_until_ready(process: subprocess.Popen[bytes], url: str) -> None:
    deadline = time.monotonic() + STARTUP_TIMEOUT_S
    while time.monotonic() < deadline and process.poll() is None:
        try:
            httpx.get(f"{url}/api/health").raise_for_status()
        except httpx.TransportError:
            time.sleep(0.05)
        else:
            return
    pytest.fail("The backend did not start. Its output above says why.")


@pytest.fixture(scope="session")
def jira_pat() -> str:
    pat = os.environ.get("JIRA_TEST_PAT")
    if not pat:
        pytest.fail("Set JIRA_TEST_PAT, or run `make test-backend` to be asked for it.")
    return pat


@pytest.fixture(scope="session")
def backend_url() -> Iterator[str]:
    with running_backend() as url:
        yield url


@pytest.fixture
def anonymous(backend_url: str) -> Iterator[httpx.Client]:
    """A browser that has not connected to Jira."""
    with httpx.Client(base_url=backend_url, timeout=RESPONSE_TIMEOUT_S) as client:
        yield client


@pytest.fixture(scope="session")
def api(backend_url: str, jira_pat: str) -> Iterator[httpx.Client]:
    """A browser connected to Jira. Do not disconnect it: all tests share it."""
    with httpx.Client(base_url=backend_url, timeout=RESPONSE_TIMEOUT_S) as client:
        client.post("/api/session", json={"pat": jira_pat}).raise_for_status()
        yield client


@pytest.fixture(scope="session")
def jira_tickets(api: httpx.Client) -> JiraTickets:
    return JiraTickets(api)
