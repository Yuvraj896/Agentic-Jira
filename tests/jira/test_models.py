import pytest

from backend.jira.models import REQUESTED_FIELDS, JiraSprint
from tests.jira_examples import sprint_text, ticket


def test_ordinary_ticket_has_no_automation_values() -> None:
    found = ticket(
        "SAM-1",
        summary="Login fails",
        status={"name": "In Progress"},
        assignee={"name": "dlevi", "displayName": "Dana Levi"},
    )

    assert found.key == "SAM-1"
    assert found.title == "Login fails"
    assert found.type == "Bug"
    assert found.status == "In Progress"
    assert found.project == "SAM"
    assert found.assignee == "Dana Levi"
    assert found.created_ms == 1767323045000
    assert found.parent_key is None
    assert found.sprint is None
    assert found.approved is False
    assert found.batch_names is None
    assert found.test_result is None
    assert found.original_key is None
    assert found.report_url is None


def test_automation_fields_are_read() -> None:
    fields: dict[str, object] = {
        "parent": {"key": "AUT-1"},
        "customfield_10104": [sprint_text(7, "SPR#7")],
        "customfield_12712": {"key": "SAM-10"},
        "customfield_12713": ["SAM_Sanity"],
        "customfield_12714": {"value": "PASS"},
        "customfield_12818": '<a href="https://ci.example.test/2">Report</a>',
        "customfield_13017": [{"value": "Yes"}],
    }

    found = ticket("AUT-2", **fields)

    assert found.parent_key == "AUT-1"
    assert found.sprint == JiraSprint(id=7, name="SPR#7")
    assert found.original_key == "SAM-10"
    assert found.batch_names == ["SAM_Sanity"]
    assert found.test_result == "PASS"
    assert found.report_url == "https://ci.example.test/2"
    assert found.approved is True


def test_only_the_fields_we_read_are_requested() -> None:
    # Descriptions and comments can contain passwords.
    assert sorted(REQUESTED_FIELDS) == [
        "assignee",
        "created",
        "customfield_10104",
        "customfield_12712",
        "customfield_12713",
        "customfield_12714",
        "customfield_12818",
        "customfield_13017",
        "issuetype",
        "parent",
        "project",
        "status",
        "summary",
    ]


@pytest.mark.parametrize(
    ("texts", "expected"),
    [
        ([], None),
        (["unreadable"], None),
        (
            [sprint_text(8, "SPR#8 1/1/26, extended"), sprint_text(7, "SPR#7")],
            JiraSprint(id=8, name="SPR#8 1/1/26, extended"),
        ),
        (["Sprint@1f[id=3,name=Last field]"], JiraSprint(id=3, name="Last field")),
    ],
)
def test_newest_sprint_is_used(texts: list[str], expected: JiraSprint | None) -> None:
    assert ticket("SAM-1", customfield_10104=texts).sprint == expected


@pytest.mark.parametrize(
    ("link", "expected"),
    [
        (
            '<a target="_blank" href="https://ci.example.test/r?a=1&amp;b=2">Open</a>',
            "https://ci.example.test/r?a=1&b=2",
        ),
        ('<a href="null">Open</a>', None),
        ('<a href="javascript:alert(1)">Open</a>', None),
        ("", None),
    ],
)
def test_report_link_must_be_a_web_address(link: str, expected: str | None) -> None:
    assert ticket("AUT-2", customfield_12818=link).report_url == expected
