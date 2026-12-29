"""The model words its JQL differently each time, so these tests check the tickets."""

import httpx
import pytest

from tests_backend.conftest import running_backend
from tests_backend.jira_tickets import JiraTickets


def test_question_about_a_team_finds_its_tickets(jira_tickets: JiraTickets) -> None:
    # Any team will do; take one that has recent tests.
    team = jira_tickets.example("PASS")["original_key"].partition("-")[0]

    tickets = jira_tickets.ask(f"Tickets of the {team} team")["tickets"]

    assert tickets
    assert {ticket["project"] for ticket in tickets} == {team}


def test_question_about_results_finds_tests(jira_tickets: JiraTickets) -> None:
    tickets = jira_tickets.ask("Failed automated tests from the last 14 days")[
        "tickets"
    ]

    assert tickets
    assert {ticket["test_result"] for ticket in tickets} == {"FAIL"}


def test_question_about_approval_finds_parent_tickets(
    jira_tickets: JiraTickets,
) -> None:
    tickets = jira_tickets.ask("Approved automation runs from the last 90 days")[
        "tickets"
    ]

    assert tickets
    assert {ticket["type"] for ticket in tickets} == {"Auto Process"}
    assert {ticket["approved"] for ticket in tickets} == {True}


def test_full_name_of_a_person_is_understood(
    api: httpx.Client, jira_tickets: JiraTickets
) -> None:
    name = api.get("/api/session").json()["user"]["display_name"]

    tickets = jira_tickets.ask(f"All tickets assigned to {name}")["tickets"]

    assert {ticket["assignee"] for ticket in tickets} <= {name}


def test_request_to_change_jira_is_declined(api: httpx.Client) -> None:
    response = api.post(
        "/api/tickets/ask", json={"question": "Close every open ticket in SAM"}
    )

    assert response.status_code == 400
    assert response.json()["detail"]


@pytest.mark.parametrize("question", ["", "   ", "x" * 2001])
def test_blank_or_oversized_question_is_refused(
    api: httpx.Client, question: str
) -> None:
    response = api.post("/api/tickets/ask", json={"question": question})

    assert response.status_code == 422


@pytest.mark.parametrize("openai_api_key", ["", "sk-not-a-real-key"])
def test_unusable_openai_key_does_not_end_the_session(
    jira_pat: str, openai_api_key: str
) -> None:
    with (
        running_backend(OPENAI_API_KEY=openai_api_key) as url,
        httpx.Client(base_url=url, timeout=60) as client,
    ):
        client.post("/api/session", json={"pat": jira_pat}).raise_for_status()
        response = client.post("/api/tickets/ask", json={"question": "open bugs"})

        assert response.status_code == 503
        assert "OPENAI_API_KEY" in response.json()["detail"]
        assert client.get("/api/session").status_code == 200
