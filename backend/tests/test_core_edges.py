"""Core edges: cells, background work, the storage choice, error handlers, the log hooks, usage rows."""

from __future__ import annotations

import threading
from datetime import date, datetime, timezone
from decimal import Decimal
from uuid import UUID

import pytest
from flask import Flask
from sqlalchemy.exc import DataError, IntegrityError, OperationalError

from src.core.files.export.cells import cell
from src.core.http import error_handlers
from src.core.runtime import background


def test_a_cell_writes_dates_ids_decimals_and_structures_as_plain_values():
    assert cell(date(2026, 1, 2)) == "2026-01-02"
    assert cell(datetime(2026, 1, 2, tzinfo=timezone.utc)).startswith("2026-01-02T00:00")
    assert cell(UUID(int=1)) == "00000000-0000-0000-0000-000000000001"
    assert cell(Decimal("1.5")) == 1.5
    assert cell({"a": [1, "é"]}) == '{"a": [1, "é"]}'


def test_background_work_runs_on_a_thread_or_a_greenlet_as_the_process_allows(monkeypatch):
    done = threading.Event()
    monkeypatch.setattr(background, "_forced_inline", lambda: False)
    monkeypatch.setattr(background, "_gevent_patched", lambda: False)
    assert background.spawn(done.set, name="probe") == "thread"
    assert done.wait(5)

    spawned = []
    import gevent

    monkeypatch.setattr(background, "_gevent_patched", lambda: True)
    monkeypatch.setattr(gevent, "spawn", lambda fn: spawned.append(fn))
    assert background.spawn(lambda: None, name="probe") == "greenlet"
    assert len(spawned) == 1


def test_without_an_object_store_files_live_on_local_disk(monkeypatch, tmp_path):
    from src.config import Config
    from src.core.files.storage import configured

    monkeypatch.setattr(Config, "STORAGE_ENDPOINT", "")
    monkeypatch.setattr(Config, "STORAGE_DIR", str(tmp_path))
    monkeypatch.setattr(configured, "_store", None)
    store = configured.for_config(reset=True)
    assert type(store).__name__ == "LocalStorage"
    monkeypatch.setattr(configured, "_store", None)


class _Api:
    def __init__(self):
        self.handlers = {}

    def errorhandler(self, kind):
        return lambda fn: self.handlers.setdefault(kind, fn)


def test_the_restx_handlers_answer_what_they_recognise_and_reraise_the_rest():
    from sqlalchemy.exc import SQLAlchemyError

    api = _Api()
    error_handlers.install_restx_error_handlers(api)
    with pytest.raises(ValueError):
        api.handlers[ValueError](ValueError("plain"))
    assert api.handlers[ValueError](ValueError("a string literal cannot contain NUL (0x00) characters"))[1] == 400
    with pytest.raises(IntegrityError):
        api.handlers[SQLAlchemyError](IntegrityError("x", {}, Exception("dup")))
    assert api.handlers[SQLAlchemyError](OperationalError("x", {}, Exception("down")))[1] == 503


def test_the_flask_handler_turns_an_outage_into_503_and_a_refused_value_into_400():
    app = Flask(__name__)
    error_handlers.install_flask_error_handlers(app)

    @app.get("/down")
    def _down():
        raise OperationalError("select 1", {}, Exception("connection refused"))

    @app.get("/refused")
    def _refused():
        raise DataError("insert", {}, Exception("numeric field overflow"))

    client = app.test_client()
    assert client.get("/down").status_code == 503
    assert client.get("/refused").status_code == 400


def test_a_log_line_or_usage_row_that_cannot_be_described_never_fails_the_request(monkeypatch):
    from src.core.runtime.logsink import hooks

    monkeypatch.setattr(hooks, "_describe", lambda status: 1 / 0)
    import src.core.auth.key_usage as key_usage

    monkeypatch.setattr(key_usage, "capture", lambda status: 1 / 0)
    app = Flask(__name__)
    hooks.install(app)

    @app.get("/ok")
    def _ok():
        from flask import g

        return {"log": getattr(g, "request_log", "unset")}

    assert app.test_client().get("/ok").status_code == 200


def test_a_usage_row_is_skipped_when_absent_and_never_raises_when_unwritable():
    from src.core.auth.key_usage import record_usage

    assert record_usage(None) is None
    assert record_usage({"not_a_column": 1}) is None


def test_a_blob_link_with_a_garbled_expiry_or_on_object_storage_is_refused(client, monkeypatch):
    from src.config import Config
    from src.core.files import storage

    blob = f"{Config.API_PREFIX}/api/files/blob"
    assert client.get(f"{blob}?key=k&signature=s&expires=soon").status_code == 400
    monkeypatch.setattr(storage, "for_config", lambda: object())
    assert client.get(f"{blob}?key=k&signature=s&expires=1").status_code == 404
