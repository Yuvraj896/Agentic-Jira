from pathlib import Path

import pytest
from pydantic import ValidationError

from backend.config import Settings


def test_settings_accept_values_as_written_in_env_file(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(
        "JIRA_BASE_URL=https://jira.example.test/\n"
        "JIRA_VERIFY_SSL=false\n"
        "CORS_ORIGINS=https://a.example.test, https://b.example.test\n"
        "SETTING_FROM_AN_OLDER_VERSION=ignored\n"
    )

    settings = Settings(_env_file=env_file)

    assert settings.jira_base_url == "https://jira.example.test"
    assert settings.jira_verify_ssl is False
    assert settings.cors_origins == ["https://a.example.test", "https://b.example.test"]


def test_example_env_file_is_complete() -> None:
    lines = Path(".env.example").read_text().splitlines()
    names = {line.partition("=")[0].lower() for line in lines if "=" in line}

    assert names == set(Settings.model_fields)


def test_settings_verify_tls_by_default() -> None:
    settings = Settings(_env_file=None, jira_base_url="https://jira.example.test")

    assert settings.jira_verify_ssl is True


def test_settings_require_jira_address() -> None:
    with pytest.raises(ValidationError, match="jira_base_url"):
        Settings(_env_file=None)
