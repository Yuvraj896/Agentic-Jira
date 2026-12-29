from pydantic import BaseModel, SecretStr

from backend.jira.models import JiraUser


class SessionRequest(BaseModel):
    pat: SecretStr


class SessionResponse(BaseModel):
    user: JiraUser
