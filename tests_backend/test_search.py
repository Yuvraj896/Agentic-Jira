"""Real tickets change, so these tests pick recent ones and compare what two searches say."""

import httpx
import pytest

from tests_backend.jira_tickets import JiraTickets


def test_large_search_returns_newest_thousand_and_the_total(
    jira_tickets: JiraTickets,
) -> None:
    body = jira_tickets.newest_tests()

    keys = [ticket["key"] for ticket in body["tickets"]]
    created = [ticket["created_ms"] for ticket in body["tickets"]]
    assert len(set(keys)) == len(keys) == 1000
    assert created == sorted(created, reverse=True)
    assert body["total"] > 1000


@pytest.mark.parametrize("result", ["PASS", "FAIL"])
def test_result_agrees_with_jira(jira_tickets: JiraTickets, result: str) -> None:
    example = jira_tickets.example(result)
    other = {"PASS": "FAIL", "FAIL": "PASS"}[result]
    jql = f"key = {example['key']} AND cf[12714] = {result}"

    matching = jira_tickets.search(jql)
    contrary = jira_tickets.search(f"key = {example['key']} AND cf[12714] = {other}")

    assert matching == {"jql": jql, "total": 1, "tickets": [example]}
    assert contrary["tickets"] == []


def test_run_leads_to_its_tests(jira_tickets: JiraTickets) -> None:
    example = jira_tickets.example("PASS")
    run_key = example["parent_key"]

    runs = jira_tickets.search(f"key = {run_key}")["tickets"]
    tests = jira_tickets.search(f'parent = {run_key} AND issuetype = "Auto Test"')

    assert [run["type"] for run in runs] == ["Auto Process"]
    assert example["key"] in [ticket["key"] for ticket in tests["tickets"]]
    assert {ticket["parent_key"] for ticket in tests["tickets"]} == {run_key}


@pytest.mark.parametrize(
    ("condition", "approved"), [("is not EMPTY", True), ("is EMPTY", False)]
)
def test_approval_agrees_with_jira(
    jira_tickets: JiraTickets, condition: str, approved: bool
) -> None:
    runs = jira_tickets.search(
        f'issuetype = "Auto Process" AND cf[13017] {condition} ORDER BY created DESC'
    )["tickets"]

    assert runs
    assert {run["approved"] for run in runs} == {approved}


def test_ordinary_ticket_is_readable(jira_tickets: JiraTickets) -> None:
    tickets = jira_tickets.search(
        "issuetype = Bug AND sprint in openSprints() AND created >= -60d"
    )["tickets"]

    assert tickets
    for ticket in tickets:
        assert ticket["project"] == ticket["key"].partition("-")[0]
        assert ticket["url"].endswith(f"/browse/{ticket['key']}")
        assert ticket["sprint"]["name"]
        assert ticket["test_result"] is None


def test_invalid_jql_is_explained(api: httpx.Client) -> None:
    response = api.post("/api/tickets/search", json={"jql": "nosuchfield = red"})

    assert response.status_code == 400
    assert "nosuchfield" in response.json()["detail"]


@pytest.mark.parametrize("jql", ["", "   ", "x" * 5001])
def test_blank_or_oversized_jql_is_refused(api: httpx.Client, jql: str) -> None:
    response = api.post("/api/tickets/search", json={"jql": jql})

    assert response.status_code == 422
