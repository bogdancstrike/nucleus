"""`--check` names every inconsistency it claims to, and each `--sync-*` mends it: seed check names."""

from __future__ import annotations

import uuid

from tests.seed_check_support import (  # noqa: F401
    _first,
    _rows,
    pytestmark,
    scratch,
    session,
)


def test_check_names_every_inconsistency_it_knows(session):
    from sqlalchemy import text

    from src.core.files import importer
    from src.core.utils.clock import now
    from src.models.business import Project, Task
    from src.models.content import Tag
    from src.models.identity import Department, User, UserSession
    from src.models.personal import Dashboard, Report, ResourceShare, SavedSearch
    from src.models.platform import AlertRule, BackgroundJob, ImportRun
    from src.seed import runner

    # Orphans can only be made with the foreign keys out of the way.
    session.execute(text("SET LOCAL session_replication_role = replica"))
    task = _first(session, Task, Task.assignee_id.is_not(None))
    task.assignee_id = uuid.uuid4()
    task.tags = ["not-a-linked-tag"]

    e1, e2, e3, e4 = _rows(session, BackgroundJob, 4, BackgroundJob.kind == "EXPORT")
    e1.payload = {}
    e2.status, e2.result, e2.processed_units, e2.total_units = "SUCCEEDED", {}, 1, 2
    e3.status, e3.result, e3.processed_units, e3.total_units = "RUNNING", {"artifact": "x.csv"}, 5, 2
    e4.status, e4.failed_units = "FAILED", 0

    a, b, c, d = _rows(session, ImportRun, 4)
    a.target_entity = "nowhere"
    b.target_entity, b.detected_columns, b.column_mapping = "task", [], {"ghost": "no_such_field"}
    b.status, b.total_rows = "COMPLETED", importer.MAX_ROWS + 1
    b.valid_rows, b.invalid_rows, b.skipped_rows, b.imported_rows = 1, 0, 0, 5
    b.staged_rows, b.errors = [{"x": 1}], [{"message": "no line"}]
    c.target_entity, c.status, c.staged_rows = "task", "DRAFT", []
    d.target_entity, d.status, d.staged_rows, d.total_rows = "task", "VALIDATED", [{"x": 1}], 3
    d.valid_rows, d.invalid_rows, d.skipped_rows = 0, 1, 0
    d.errors = [{"line": 1, "message": "a"}, {"line": 2, "message": "b"}]

    person = _first(session, User, User.email == "admin@nucleus.example")
    from sqlalchemy import func, select

    someone = session.scalar(select(UserSession.user_id).where(UserSession.user_id.is_not(None))
                             .group_by(UserSession.user_id).having(func.count() > 1).limit(1))
    s1, s2 = _rows(session, UserSession, 2, UserSession.user_id == someone)
    s1.is_current = s2.is_current = True
    s2.revoked_at = now()
    person.manager_id = person.id
    person.email = "renamed@nucleus.example"

    report = _first(session, Report)
    report.is_favorite = True
    report.dimensions = ["status", "priority", "nowhere"]
    report.metrics = ["median:x", "sum:"]
    other = _rows(session, Report, 2)[1]
    other.resource_type = "nowhere"

    share = _first(session, ResourceShare)
    if share is not None:
        share.permission = "EDIT"
    search = _first(session, SavedSearch, SavedSearch.owner_id.is_not(None))
    session.add(ResourceShare(resource_type="saved_search", resource_id=str(search.id),
                              user_id=search.owner_id, permission="VIEW"))

    project = _first(session, Project)
    project.task_count = (project.task_count or 0) + 5
    _first(session, Dashboard).scope = "GALAXY"
    tag = _first(session, Tag)
    tag.usage_count = (tag.usage_count or 0) + 7
    _first(session, Department, Department.deleted_at.is_(None)).headcount = 999

    r1, r2, r3 = _rows(session, AlertRule, 3, AlertRule.enabled.is_(True), AlertRule.deleted_at.is_(None))
    r1.resource_type = "nowhere"
    r2.condition_tree = {"type": "group", "children1": {"a": {"type": "rule", "properties": {
        "field": "no_such_field", "operator": "equal", "value": ["x"]}}}}
    r3.actions = [{"kind": "TELEPORT"}]
    session.flush()

    problems = "\n".join(runner.verify(session))
    expected = [
        "tasks.assignee_id: 1 rows point at a missing parent",
        f"{e1.reference}: export names no dataset",
        f"{e2.reference}: a finished export with no file",
        f"{e2.reference}: finished without processing every unit",
        f"{e3.reference}: an unfinished export claiming a file",
        f"{e3.reference}: 5 of 2 units processed",
        f"{e4.reference}: a failed export that failed nothing",
        f"{a.reference}: imports into nowhere, which is not a dataset",
        f"{b.reference}: maps columns the file does not have: ['ghost']",
        f"{b.reference}: maps onto fields task does not accept: ['no_such_field']",
        f"past the {importer.MAX_ROWS} an import may carry",
        f"{b.reference}: imported 5 of 1 valid rows",
        f"{b.reference}: completed without importing every valid row",
        f"{b.reference}: has finished and still holds a copy of the file",
        f"{b.reference}: an error with no line number",
        f"{c.reference}: is open and holds no rows",
        f"{d.reference}: holds 1 rows and claims 3",
        f"{d.reference}: is validated with no valid row in it",
        f"{d.reference}: reports problems on 2 lines and counts 1 invalid",
        "sessions each claim to be the current one",
        "revoked session(s) still marked current",
        "reports: 1 row(s) still carry the old is_favorite flag",
        "rows share a search with its own owner",
        "users manage themselves",
        "projects.task_count: 1 projects disagree",
        "persona admin@nucleus.example is missing",
        "carry scope GALAXY",
        "task.tags: 1 records disagree with their tag links",
        "tags.usage_count: 1 tags disagree",
        "report(s) groups by more than two columns",
        "report(s) cannot group",
        "report(s) median is not an aggregation",
        "report(s) cannot sum",
        "report(s) names dataset nowhere, which does not exist",
        "automation(s) watch dataset nowhere, which does not exist",
        "automation(s) cannot compile their condition",
        "automation(s) carry no action this platform can run",
        "says 999 people",
    ]
    if share is not None:
        expected.append("rows grant more than VIEW")
    missing = [line for line in expected if line not in problems]
    assert not missing, f"--check did not report: {missing}\n\nit said:\n{problems}"
