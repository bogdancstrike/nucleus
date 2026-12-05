"""One set of rules turns a form value: record coercion reporting."""

from __future__ import annotations

import pytest

from src.core.http.errors import NotFoundError, ValidationError
from src.services.records import writes as rw
from tests.patching import patch_package


@pytest.mark.database
def test_an_import_hears_every_problem_and_a_form_hears_the_first(app):
    from src.core.data.db import session_scope
    from src.services.records.explorer import resources

    task = resources()["task"]
    required = [name for name, spec in task.writable.items() if spec.required]
    with session_scope() as session:
        values, problems = rw.coerce(session, task, {"status": "LOST", "priority": "HUGE"}, creating=True)
        fields = {problem["field"] for problem in problems}
        assert {"status", "priority"} <= fields and set(required) - {"status", "priority"} <= fields
        assert values == {}

        assert rw.coerce(session, task, {"no_such": 1}, creating=False)[1][0]["message"] == \
            "Those fields cannot be written."
        assert rw.coerce(session, task, {}, creating=False)[1][0]["message"] == "Nothing to write."
        if required:
            empty = rw.coerce(session, task, {required[0]: "   "}, creating=False)[1]
            assert empty[0]["message"].endswith("cannot be empty.")

        with pytest.raises(ValidationError):
            rw._coerced(session, task, {"status": "LOST"}, creating=False)

        reference = next((task.fields.by_name[name] for name in task.writable
                          if task.fields.by_name[name].kind == "uuid"), None)
        if reference is not None:
            with pytest.raises(NotFoundError):
                rw._value(session, reference, task.writable[reference.name],
                          "00000000-0000-0000-0000-000000000000")
        read_only = next((r for r in resources().values() if not r.writable), None)
        if read_only is not None:
            assert "read-only" in rw.coerce(session, read_only, {"x": 1}, creating=True)[1][0]["message"]
        session.rollback()


@pytest.mark.database
def test_a_lost_race_for_an_identifier_is_retried_and_then_named(client, monkeypatch):
    """Two writers can compute the same `TSK-` number; the loser retries in a savepoint.

    Simulated by handing the first attempt a number that is already taken.
    """
    from sqlalchemy import select

    from src.core.data.db import session_scope
    from src.models.business import Task
    from tests.personas import PREFIX, sign_in

    headers = sign_in(monkeypatch, "admin")
    with session_scope() as session:
        taken = session.scalar(select(Task.reference).where(Task.reference.like("TSK-%")).limit(1))
    real = rw._next_identifier
    calls = {"n": 0}

    def first_one_taken(session, resource):
        calls["n"] += 1
        return taken if calls["n"] == 1 else real(session, resource)

    patch_package(monkeypatch, rw, "_next_identifier", first_one_taken)
    made = client.post(f"{PREFIX}/api/records/task", json={"title": "Race probe"}, headers=headers)
    assert made.status_code == 201, made.get_json()
    assert calls["n"] == 2 and made.get_json()["subtitle"] != taken

    # Every attempt taken: a conflict that says to try again, not a 500.
    patch_package(monkeypatch, rw, "_next_identifier", lambda session, resource: taken)
    lost = client.post(f"{PREFIX}/api/records/task", json={"title": "Race probe"}, headers=headers)
    assert lost.status_code == 409 and "Try again" in lost.get_json()["message"]
