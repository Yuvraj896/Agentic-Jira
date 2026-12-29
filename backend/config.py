from functools import lru_cache
from typing import Annotated

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    """Read from `.env` and the environment; `JIRA_BASE_URL` fills `jira_base_url`."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore", frozen=True)

    jira_base_url: str
    jira_verify_ssl: bool = True
    jira_timeout_seconds: float = 30

    openai_api_key: SecretStr = SecretStr("")
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-6-luna"
    openai_timeout_seconds: float = 45

    session_ttl_seconds: int = 8 * 60 * 60
    cookie_secure: bool = False
    # NoDecode: the value is a comma-separated list, not JSON.
    cors_origins: Annotated[list[str], NoDecode] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    @field_validator("cors_origins", mode="before")
    @classmethod
    def split_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    @field_validator("jira_base_url")
    @classmethod
    def strip_trailing_slash(cls, value: str) -> str:
        return value.rstrip("/")


@lru_cache
def get_settings() -> Settings:
    return Settings()
