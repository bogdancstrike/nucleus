"""`--check` names every inconsistency it claims to, and each `--sync-*` mends it: seed check reports."""

from __future__ import annotations

from tests.seed_check_support import (  # noqa: F401
    _first,
    _rows,
    pytestmark,
    scratch,
    session,
)


def test_the_repairs_mend_what_check_reports(session):
    # Sessions: two "current", one of them revoked.
    from sqlalchemy import func, select

    from src.core.utils.clock import now
    from src.models.business import Task
    from src.models.content import Tag
    from src.models.identity import Department, UserSession
    from src.models.personal import Favorite, Report, SavedSearch
    from src.models.platform import AlertRule, FeatureFlag
    from src.seed import catalog, runner

    someone = session.scalar(select(UserSession.user_id).where(UserSession.user_id.is_not(None))
                             .group_by(UserSession.user_id).having(func.count() > 1).limit(1))
    s1, s2 = _rows(session, UserSession, 2, UserSession.user_id == someone)
    s1.is_current = s2.is_current = True
    s2.revoked_at = now()
    # Favourites still in the old per-row flags — one already bookmarked.
    report = _first(session, Report, Report.owner_id.is_not(None))
    report.is_favorite = True
    search = _first(session, SavedSearch, SavedSearch.owner_id.is_not(None))
    search.is_favorite = True
    session.add(Favorite(user_id=search.owner_id, resource_type="saved_search",
                         resource_id=str(search.id), label="x", url="/x", icon="search", position=99))
    # Tags out of step both ways, and a stale count.
    task = _first(session, Task, Task.tags.is_(None))
    task.tags = ["stale"]
    tag = _first(session, Tag)
    tag.usage_count = 999
    # A headcount nobody counted.
    department = _first(session, Department, Department.deleted_at.is_(None))
    department.headcount = 999
    # A navigation flag switched off at a rollout.
    flag = _first(session, FeatureFlag, FeatureFlag.key.in_(sorted(catalog.NAVIGATION_FLAGS)))
    flag.enabled, flag.rollout_percentage = False, 5
    # Saved searches: an undeclared filter key, and a missing list view.
    search.filters = {"q": "overdue", "status": "OPEN"}
    first_view = catalog.LIST_VIEWS[0][0]
    for row in session.scalars(select(SavedSearch).where(SavedSearch.name == first_view)):
        row.deleted_at = now()
    # Reports and automations that cannot run.
    broken = _rows(session, Report, 2)
    broken[0].dimensions, broken[0].metrics = ["nowhere"], ["median:x"]
    r1, r2, r3 = _rows(session, AlertRule, 3, AlertRule.deleted_at.is_(None))
    r1.resource_type, r1.enabled = "nowhere", True
    r2.condition_tree = {"type": "group", "children1": {"a": {"type": "rule", "properties": {
        "field": "no_such_field", "operator": "equal", "value": ["x"]}}}}
    r3.actions = [{"type": "notify", "audience": "OWNERS", "title": "t"}, {"kind": "TELEPORT"}, "junk"]
    session.flush()

    assert runner.sync_sessions(session)["corrected"] >= 1
    moved = runner.sync_favorites(session)
    assert moved == {"moved": 1, "already_bookmarked": 1}
    tags = runner.sync_tags(session)
    assert tags["cleared"] >= 1 and tags["recounted"] >= 1
    assert runner.sync_org(session)["corrected"] >= 1
    assert runner.sync_flags(session)["repaired"] == 1
    searches = runner.sync_searches(session)
    assert searches["cleaned"] >= 1 and searches["added"] >= 1
    assert runner.sync_reports(session)["repaired"] >= 1
    automations = runner.sync_automations(session)
    assert automations["paused"] >= 1 and automations["repaired"] >= 2
    session.flush()

    assert runner.verify(session) == []
    assert search.filters == {"status": "OPEN"}
    assert flag.enabled and flag.rollout_percentage == 100
    assert r1.enabled is False
    assert r3.actions[0]["kind"] == "NOTIFY" and all(a["kind"] != "TELEPORT" for a in r3.actions)

    # And each is idempotent: a second pass finds nothing.
    assert runner.sync_favorites(session)["moved"] == 0
    assert runner.sync_flags(session)["repaired"] == 0
    assert runner.sync_searches(session)["added"] == 0
