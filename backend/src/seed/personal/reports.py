"""Seed data for personal: _reports, _bookmarkable, _favorites."""

from __future__ import annotations

from src.seed import catalog
from src.seed.personal.dashboards import _analysable
from src.seed.personal.saved_searches import SCOPES, _audience
from src.seed.world import World


def _notification_preferences(world: World) -> None:
    from src.models.personal import NotificationPreference

    rng = world.rng.derive("notification-prefs")
    for user in world.users:
        for category in catalog.NOTIFICATION_CATEGORIES:
            world.notification_preferences.append(
                NotificationPreference(
                    id=rng.uuid(),
                    user_id=user.id,
                    category=category,
                    in_app=rng.chance(0.92),
                    # Security notices default to email regardless of taste —
                    # the one category nobody should be able to silence quietly.
                    email=True if category == "SECURITY" else rng.chance(0.4),
                    push=rng.chance(0.18),
                    digest=rng.weighted((("INSTANT", 0.6), ("DAILY", 0.28), ("WEEKLY", 0.12))),
                    quiet_hours_start=rng.maybe("22:00", 0.35),
                    quiet_hours_end=rng.maybe("07:00", 0.35),
                    created_at=user.created_at,
                )
            )


def _reports(world: World) -> None:
    from src.models.personal import Report

    rng = world.rng.derive("reports")
    audience = _audience(world)
    if not audience:
        return

    for index in range(world.scale.reports):
        name, resource_type, visualization = catalog.REPORT_NAMES[index % len(catalog.REPORT_NAMES)]
        owner = rng.pick(audience)
        groupable, measurable = _analysable(resource_type)
        if not groupable:
            # A dataset nothing can be grouped by cannot hold a report. Better
            # one report fewer than one that answers an error.
            continue

        # At most two: the compiler refuses a third, and a report stored with
        # three is a saved question nobody can ever run.
        dimensions = rng.sample(tuple(groupable), min(rng.integer(1, 2), len(groupable)))
        # `count` always works; a column measure needs a numeric column, and
        # the stored form is `aggregation:field` (`services/reports`).
        metrics = ["count"]
        if measurable and rng.chance(0.6):
            metrics = [f"{rng.pick(('sum', 'avg', 'max'))}:{rng.pick(tuple(measurable))}"]

        world.reports.append(
            Report(
                id=rng.uuid(),
                name=name if index < len(catalog.REPORT_NAMES) else f"{name} ({index // len(catalog.REPORT_NAMES) + 1})",
                description=rng.maybe("Distributed to the leadership list each Monday.", 0.4),
                resource_type=resource_type,
                owner_id=owner.id,
                organization_id=owner.organization_id,
                scope=rng.weighted(SCOPES),
                dimensions=dimensions,
                metrics=metrics,
                filters={"period": "last_30_days"},
                # The first grouping, not a third name: `group_by` that names
                # a column the dimensions do not is a fourth opinion about the
                # same question.
                group_by=dimensions[0],
                sort=metrics[0].partition(":")[0],
                order="desc",
                period=rng.pick(("last_7_days", "last_30_days", "last_90_days", "current_year")),
                visualization=visualization,
                # Not `is_favorite` — see the saved-search generator above.
                last_run_at=rng.maybe(rng.recent(days=14), 0.8),
                run_count=rng.integer(0, 500),
                schedule=rng.maybe(rng.pick(("0 7 * * 1", "0 6 1 * *", "0 8 * * *")), 0.3),
                created_at=rng.ago(days_min=10, days_max=500),
            )
        )
