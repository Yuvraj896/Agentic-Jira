"""Jira custom field IDs and automation issue types.

This is the only module that names them. `.agents/skills/jira-data` explains what they mean.
"""

SPRINT = "customfield_10104"
ORIGINAL_TEST = "customfield_12712"
BATCH_NAMES = "customfield_12713"
TEST_RESULT = "customfield_12714"
REPORT_LINK = "customfield_12818"
RUN_APPROVED = "customfield_13017"

RUN_TYPE = "Auto Process"
TEST_TYPE = "Auto Test"


def jql_name(field_id: str) -> str:
    """Return the name JQL uses for a custom field, for example `cf[12714]`."""
    return f"cf[{field_id.removeprefix('customfield_')}]"
