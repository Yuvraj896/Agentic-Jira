from typing import Any

import httpx

type Json = dict[str, Any]


class JiraTickets:
    """Searches Jira through the API, and finds real tickets to test with."""

    def __init__(self, api: httpx.Client) -> None:
        self._api = api
        self._newest_tests: Json | None = None

    def search(self, jql: str) -> Json:
        response = self._api.post("/api/tickets/search", json={"jql": jql})
        assert response.status_code == 200, response.text
        body: Json = response.json()
        return body

    def ask(self, question: str) -> Json:
        response = self._api.post("/api/tickets/ask", json={"question": question})
        assert response.status_code == 200, response.text
        body: Json = response.json()
        return body

    def newest_tests(self) -> Json:
        """Return the newest test results. Far more exist than one answer can hold."""
        if self._newest_tests is None:
            self._newest_tests = self.search(
                'issuetype = "Auto Test" ORDER BY created DESC'
            )
        return self._newest_tests

    def example(self, test_result: str) -> Json:
        """Return a recent ticket whose test ended with `test_result`."""
        for ticket in self.newest_tests()["tickets"]:
            if ticket["test_result"] == test_result:
                example: Json = ticket
                return example
        raise AssertionError(f"Jira has no recent {test_result} test to check against.")
