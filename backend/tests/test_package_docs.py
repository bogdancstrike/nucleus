"""Every package documents itself in a docs.md: its purpose, modules, entry points and neighbours.

The docs.md sits next to the code it describes, so a reader who opens a
directory finds the map before the files, and a change that adds a module
is reviewed beside the page that should mention it.
"""

from __future__ import annotations

from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]

#: Directories that are not Python packages but are documented all the same.
DOCUMENTED = ("", "tests", "migrations", "maps")


def _packages() -> list[str]:
    found = []
    for init in (BACKEND / "src").rglob("__init__.py"):
        rel = init.parent.relative_to(BACKEND).as_posix()
        if "__pycache__" in rel:
            continue
        found.append(rel)
    return sorted(found)


def test_every_package_under_src_has_a_docs_md():
    missing = [rel for rel in _packages() if not (BACKEND / rel / "docs.md").is_file()]
    assert not missing, "add a docs.md (purpose, modules, entry points, neighbours) to: " + ", ".join(missing)


def test_the_backend_root_tests_migrations_and_maps_are_documented_too():
    missing = [rel or "backend/" for rel in DOCUMENTED if not (BACKEND / rel / "docs.md").is_file()]
    assert not missing, f"missing docs.md in {missing}"


def test_a_docs_md_opens_with_a_title_and_says_something():
    for rel in [*_packages(), *DOCUMENTED]:
        text = (BACKEND / rel / "docs.md").read_text()
        assert text.startswith("# "), f"{rel}/docs.md should open with a '# ' title"
        assert len(text.split()) >= 25, f"{rel}/docs.md is too thin to tell a reader anything"
