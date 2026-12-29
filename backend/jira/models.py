"""Jira's answers in our own terms. Each alias says where Jira keeps the value."""

import re
from datetime import datetime
from html import unescape
from typing import Annotated

from pydantic import AliasPath, BaseModel, BeforeValidator, ConfigDict, Field

from backend.jira.fields import (
    BATCH_NAMES,
    ORIGINAL_TEST,
    REPORT_LINK,
    RUN_APPROVED,
    SPRINT,
    TEST_RESULT,
)

SPRINT_ID_RE = re.compile(r"[\[,]id=(\d+)")
SPRINT_NAME_RE = re.compile(r"[\[,]name=(.*?)(?:,\w+=|\]$)")
WEB_LINK_RE = re.compile(r"""href=["']?(https?://[^"'\s>]+)""", re.IGNORECASE)


class JiraUser(BaseModel):
    username: str = Field(validation_alias="name")
    display_name: str = Field(validation_alias="displayName")


class JiraSprint(BaseModel):
    id: int
    name: str


def read_time(text: str) -> int:
    return int(datetime.fromisoformat(text).timestamp() * 1000)


def read_newest_sprint(texts: list[str] | None) -> JiraSprint | None:
    """Read Jira's sprints, each sent as text: `...Sprint@1f[id=365,name=...]`."""
    sprints = []
    for text in texts or []:
        sprint_id = SPRINT_ID_RE.search(text)
        name = SPRINT_NAME_RE.search(text)
        if sprint_id and name:
            sprints.append(JiraSprint(id=int(sprint_id[1]), name=name[1]))
    return max(sprints, key=lambda sprint: sprint.id, default=None)


def read_web_link(html: str | None) -> str | None:
    """Return the address in Jira's HTML link, whose target can be the word `null`."""
    link = WEB_LINK_RE.search(html or "")
    if link is None:
        return None
    return unescape(link[1])


class JiraTicket(BaseModel):
    """One Jira ticket, as the UI receives it."""

    model_config = ConfigDict(use_attribute_docstrings=True)

    key: str
    url: str = ""
    """Filled in by `JiraClient`, which knows Jira's address."""
    title: str = Field(validation_alias=AliasPath("fields", "summary"))
    type: str = Field(validation_alias=AliasPath("fields", "issuetype", "name"))
    status: str = Field(validation_alias=AliasPath("fields", "status", "name"))
    project: str = Field(validation_alias=AliasPath("fields", "project", "key"))
    assignee: str | None = Field(
        None, validation_alias=AliasPath("fields", "assignee", "displayName")
    )
    sprint: Annotated[JiraSprint | None, BeforeValidator(read_newest_sprint)] = Field(
        None, validation_alias=AliasPath("fields", SPRINT)
    )
    created_ms: Annotated[int, BeforeValidator(read_time)] = Field(
        validation_alias=AliasPath("fields", "created")
    )
    parent_key: str | None = Field(
        None, validation_alias=AliasPath("fields", "parent", "key")
    )
    """The run a test result belongs to."""

    approved: Annotated[bool, BeforeValidator(bool)] = Field(
        False, validation_alias=AliasPath("fields", RUN_APPROVED)
    )
    """Set on a run (`Auto Process`). An approved run can still contain failures."""
    batch_names: list[str] | None = Field(
        None, validation_alias=AliasPath("fields", BATCH_NAMES)
    )
    """Set on a run, for example SAM_Sanity."""

    test_result: str | None = Field(
        None, validation_alias=AliasPath("fields", TEST_RESULT, "value")
    )
    """Set on a test (`Auto Test`): PASS, FAIL or SKIPPED; null until it finishes."""
    original_key: str | None = Field(
        None, validation_alias=AliasPath("fields", ORIGINAL_TEST, "key")
    )
    """Set on a test: the ticket that describes it. SAM-1657 belongs to team SAM."""
    report_url: Annotated[str | None, BeforeValidator(read_web_link)] = Field(
        None, validation_alias=AliasPath("fields", REPORT_LINK)
    )
    """Set on a test."""


class JiraSearchResult(BaseModel):
    tickets: list[JiraTicket] = Field(validation_alias="issues")
    total: int
    """How many tickets match in Jira, including those beyond the limit."""


REQUESTED_FIELDS = [
    str(field.validation_alias.path[1])
    for field in JiraTicket.model_fields.values()
    if isinstance(field.validation_alias, AliasPath)
]
"""What `JiraClient` asks Jira for: the fields used above and nothing else."""
