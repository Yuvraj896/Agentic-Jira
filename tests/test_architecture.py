"""Checks the structure rules in docs-dev/architecture.md."""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "backend"


def list_imports(folder: Path) -> set[str]:
    """Return everything the folder's modules import, as full dotted names."""
    paths = list(folder.rglob("*.py"))
    assert paths

    names = set()
    for path in paths:
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.ImportFrom):
                names |= {f"{node.module}.{alias.name}" for alias in node.names}
            elif isinstance(node, ast.Import):
                names |= {alias.name for alias in node.names}
    return names


def test_jira_does_not_know_the_api() -> None:
    names = list_imports(BACKEND / "jira")

    assert [name for name in names if name.startswith("backend.api")] == []


def test_features_do_not_use_each_other() -> None:
    features = [path.parent for path in (BACKEND / "api").glob("*/router.py")]
    assert len(features) > 1

    violations = []
    for feature in features:
        others = tuple(
            f"backend.api.{other.name}." for other in features if other != feature
        )
        imports = list_imports(feature)
        violations += [name for name in imports if name.startswith(others)]

    assert violations == []


def test_one_module_talks_to_openai() -> None:
    paths = [
        str(path.relative_to(BACKEND))
        for path in BACKEND.rglob("*.py")
        if "AsyncOpenAI" in path.read_text()
    ]

    assert paths == ["api/tickets/service.py"]


def test_custom_field_ids_live_in_one_module() -> None:
    owners = [
        str(path.relative_to(BACKEND))
        for path in BACKEND.rglob("*.py")
        if any(marker in path.read_text() for marker in ("customfield_1", "cf[1"))
    ]

    assert owners == ["jira/fields.py"]


def test_backend_suite_is_black_box() -> None:
    names = list_imports(ROOT / "tests_backend")

    assert [name for name in names if name.partition(".")[0] == "backend"] == []


def test_folders_have_no_init_files() -> None:
    folders = ("backend", "tests", "tests_backend", "tests_ui")

    assert [p for folder in folders for p in (ROOT / folder).rglob("__init__.py")] == []
