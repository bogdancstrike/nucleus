"""Seed repairs at their edges: automations with nothing to watch, saved searches with no owner, a short inbox."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from sqlalchemy import select

from src.core.data.db import session_scope
from src.services.records import explorer
from tests.patching import patch_package


class _Found(list):
    def unique(self):
        return self

    def one_or_none(self):
        return self.person

    def first(self):
        return None

    def all(self):
        return list(self)


class _Session:
    def __init__(self, rows, person=None):
        self.rows, self.person = rows, person

    def scalars(self, *_a, **_k):
        found = _Found(self.rows)
        found.person = self.person
        return found

    def scalar(self, *_a, **_k):
        return None

    def flush(self):
        pass


def test_an_automation_on_a_dataset_with_nothing_to_watch_is_paused_and_one_without_actions_notifies(monkeypatch):
    from src.seed.runner.repairs import automations

    gone = SimpleNamespace(resource_type="gone", enabled=False)
    blind = SimpleNamespace(resource_type="task", enabled=True, condition_tree={"nonsense": True}, actions=[])
    silent = SimpleNamespace(resource_type="task", enabled=True, condition_tree=None, actions=[{"kind": "DANCE"}])
    monkeypatch.setattr(automations, "_derived_condition", lambda resource: None)
    counts = automations.sync_automations(_Session([gone, blind]))
    assert counts["paused"] == 1 and blind.enabled is False and gone.enabled is False

    monkeypatch.undo()
    automations.sync_automations(_Session([silent]))
    assert silent.actions[0]["kind"] == "NOTIFY"


def test_saved_searches_skip_unknown_datasets_and_need_a_persona_to_own_a_view(monkeypatch):
    from src.seed.runner.repairs.searches import sync_searches

    stray = SimpleNamespace(resource_type="gone", filters={"a": 1})
    assert sync_searches(_Session([stray])) == {"cleaned": 0, "added": 0}
    patch_package(monkeypatch, explorer, "resources", lambda: {})
    assert sync_searches(_Session([], person=SimpleNamespace(id=None)))["added"] == 0


def test_wiki_pages_on_an_empty_database_link_to_no_records(monkeypatch):
    from src.seed.collab import wiki_pages

    monkeypatch.setattr(wiki_pages, "_first", lambda *a, **k: None)
    pages = wiki_pages._wiki_pages(None)
    assert pages and all(isinstance(entries, list) for entries in pages.values())


@pytest.mark.database
def test_a_persona_with_an_empty_inbox_gets_threads_topped_up():
    from src.models.content import EmailThread
    from src.models.identity import User
    from src.seed.runner.repairs.mail import sync_mailboxes

    with session_scope() as session:
        admin = session.scalar(select(User).where(User.username == "admin"))
        for thread in session.scalars(select(EmailThread).where(
                EmailThread.owner_id == admin.id, EmailThread.folder == "INBOX", EmailThread.deleted_at.is_(None))):
            thread.folder = "ARCHIVE"
        session.flush()
        assert sync_mailboxes(session)["added"] >= 1
