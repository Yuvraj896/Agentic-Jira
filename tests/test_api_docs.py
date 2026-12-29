"""The UI is built from docs-dev/api.md, so it must match the code."""

import json
import re
from pathlib import Path

from backend.api.tickets.models import TicketsResponse
from backend.jira.fields import (
    ORIGINAL_TEST,
    REPORT_LINK,
    SPRINT,
    TEST_RESULT,
    TEST_TYPE,
)
from backend.main import app
from tests.jira_examples import sprint_text, ticket

API_DOC = Path(__file__).resolve().parents[1] / "docs-dev" / "api.md"


def test_every_endpoint_is_documented() -> None:
    documented = set(
        re.findall(
            r"^\| `([A-Z]+)`\s*\| `(/api/\S+)`", API_DOC.read_text(), re.MULTILINE
        )
    )

    endpoints = set()
    for path, operations in app.openapi()["paths"].items():
        endpoints |= {(method.upper(), path) for method in operations}

    assert documented == endpoints


def test_example_is_what_the_api_returns() -> None:
    blocks = re.findall(r"```json\n(.*?)```", API_DOC.read_text(), re.DOTALL)
    assert len(blocks) == 1
    result = ticket(
        "AUT-2",
        issuetype={"name": TEST_TYPE},
        parent={"key": "AUT-1"},
        **{
            SPRINT: [sprint_text(7, "SPR#7")],
            TEST_RESULT: {"value": "PASS"},
            ORIGINAL_TEST: {"key": "SAM-10"},
            REPORT_LINK: '<a href="https://ci.example.test/report/2">Report</a>',
        },
    )
    result.url = "https://jira.example.test/browse/AUT-2"

    response = TicketsResponse(jql="parent = AUT-1", total=1, tickets=[result])

    assert json.loads(blocks[0]) == response.model_dump(mode="json")
