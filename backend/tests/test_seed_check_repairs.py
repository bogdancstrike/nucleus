"""`--check` names every inconsistency it claims to, and each `--sync-*` mends it: seed check repairs."""

from __future__ import annotations

from tests.patching import patch_package
from tests.seed_check_support import (  # noqa: F401
    _rows,
    pytestmark,
    scratch,
    session,
)


def test_the_import_and_export_repairs_make_every_run_describable(session, tmp_path):
    """`--sync-imports` and `--sync-exports` on runs and exports that had drifted."""
    from src.core.files import importer
    from src.core.files.storage import LocalStorage
    from src.models.platform import BackgroundJob, ImportRun
    from src.seed import exports as export_files
    from src.seed import imports as import_seed

    a, b, c, d = _rows(session, ImportRun, 4)
    a.target_entity = "nowhere"                          # unreadable: left alone, counted
    b.target_entity, b.detected_columns, b.column_mapping = "task", [], {"ghost": "no_such_field"}
    b.status, b.total_rows, b.invalid_rows, b.skipped_rows = "COMPLETED", importer.MAX_ROWS * 2, 40, 10
    b.staged_rows, b.errors = [{"x": 1}], [{"row": 3}]  # the old error shape: no line
    c.target_entity, c.status, c.staged_rows, c.total_rows = "task", "DRAFT", [], 25
    d.target_entity, d.status, d.staged_rows, d.total_rows = "task", "VALIDATED", [], 30
    d.valid_rows, d.invalid_rows, d.skipped_rows = 0, 30, 0
    session.flush()

    result = import_seed.materialise(session)
    assert result["unreadable"] >= 1 and result["repaired"] >= 3 and result["staged"] >= 2
    assert b.total_rows <= importer.MAX_ROWS and b.staged_rows is None
    assert b.imported_rows == b.valid_rows == b.total_rows - b.invalid_rows - b.skipped_rows
    assert all("line" in problem for problem in (b.errors or []))
    assert c.step == "MAPPING" and 0 < len(c.staged_rows) == c.total_rows
    assert d.valid_rows > 0 and d.step == "PREVIEW"

    e1, e2, e3, e4 = _rows(session, BackgroundJob, 4, BackgroundJob.kind == "EXPORT")
    e1.payload = {}                                                     # cannot be planned
    # A legacy reference whose natural EXP- number is already taken.
    e2.reference = f"JOB-{int(e3.reference.split('-')[1]):07d}"
    e2.status, e2.result = "SUCCEEDED", {}                              # claims nothing
    e3.status, e3.result, e3.processed_units, e3.total_units = "FAILED", {"artifact": "x.csv"}, 3, 4
    e4.payload = {"entity": "ticket"}                                   # the legacy payload shape
    e4.status = "QUEUED"
    session.flush()

    store = LocalStorage(str(tmp_path / "objects"), secret="test", prefix="/files")
    fixed = export_files.materialise(session, store)
    assert fixed["renamed"] >= 1 and fixed["unreadable"] >= 1
    assert e2.reference.startswith("EXP-") and e2.result.get("artifact")
    assert store.stat(e2.result["artifact"]) is not None
    assert not (e3.result or {}).get("artifact") and e3.failed_units >= 1
    assert e4.payload.get("resource_type") and e4.processed_units == 0
    # A second pass has nothing left to write.
    assert export_files.materialise(session, store)["renamed"] == 0


def test_the_command_line_reports_drift_and_the_repairs_clear_it(scratch, monkeypatch, tmp_path, capsys):
    """The operator's view: `--check` exits 1 naming the drift; each repair says what it did.

    Last in the module because it commits to the scratch world — and leaves it
    consistent again, which is what it asserts.
    """
    from sqlalchemy import text

    from src.core.files import storage
    from src.core.auth import ROLE_DEFAULTS
    from src.core.files.storage import LocalStorage
    from src.seed.__main__ import main

    store = LocalStorage(str(tmp_path / "objects"), secret="test", prefix="/files")
    patch_package(monkeypatch, storage, "for_config", lambda **_kwargs: store)

    with scratch.begin() as connection:
        connection.execute(text("ALTER TABLE tags DROP COLUMN description"))
        connection.execute(text(
            "UPDATE departments SET headcount = 999 WHERE id = (SELECT id FROM departments "
            "WHERE deleted_at IS NULL ORDER BY id LIMIT 1)"))
        code, definition = next(iter(ROLE_DEFAULTS.items()))
        connection.execute(text("UPDATE roles SET permissions = array_remove(permissions, :p) WHERE code = :c"),
                           {"p": definition["permissions"][0], "c": code})
        connection.execute(text(
            "UPDATE background_jobs SET payload = '{}'::jsonb WHERE id = (SELECT id FROM background_jobs "
            "WHERE kind = 'EXPORT' ORDER BY id LIMIT 1)"))
        connection.execute(text(
            "UPDATE import_runs SET target_entity = 'nowhere' WHERE id = (SELECT id FROM import_runs "
            "ORDER BY id LIMIT 1)"))

    # A column the check itself reads is gone: it says so instead of crashing.
    assert main(["--check"]) == 1
    out = capsys.readouterr().out
    assert "schema is behind the model" in out and "--sync-schema' first" in out

    assert main(["--sync-schema"]) == 0
    assert "+ tags.description" in capsys.readouterr().out
    assert main(["--sync-org"]) == 0
    assert main(["--sync-roles"]) == 0
    assert f"{code}: +" in capsys.readouterr().out
    assert main(["--sync-exports"]) == 0
    assert "cannot be read" in capsys.readouterr().out
    assert main(["--sync-imports"]) == 0
    assert "cannot be imported into" in capsys.readouterr().out

    # The schema matches again, so the rows are read and the drift named.
    with scratch.begin() as connection:
        connection.execute(text(
            "UPDATE departments SET headcount = 998 WHERE id = (SELECT id FROM departments "
            "WHERE deleted_at IS NULL ORDER BY id LIMIT 1)"))
    assert main(["--check"]) == 1
    assert "says 998 people" in capsys.readouterr().out
    assert main(["--sync-org"]) == 0
    capsys.readouterr()

    # Not repairable by a sync — the operator is told what is left.
    assert main(["--check"]) == 1
    left = capsys.readouterr().out
    assert "dataset has problems" in left and "people, has" not in left and "schema is behind" not in left
