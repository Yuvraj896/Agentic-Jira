from backend.api.tickets.prompt import INSTRUCTIONS


def test_instructions_name_automation_fields_as_jql_does() -> None:
    assert "cf[12714] is its result" in INSTRUCTIONS
    assert "cf[13017] is not EMPTY means QA approved" in INSTRUCTIONS
    assert "customfield_" not in INSTRUCTIONS
