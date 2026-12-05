"""Seed data for business: _projects, _calendar."""

from __future__ import annotations

from datetime import timedelta

from src.core import vocabulary
from src.seed import catalog
from src.seed.world import World


def _calendar(world: World) -> None:
    from src.models.business import CalendarEvent

    rng = world.rng.derive("calendar")
    projects_by_org: dict = {}
    for project in world.projects:
        projects_by_org.setdefault(project.organization_id, []).append(project)
    tasks_by_project: dict = {}
    for task in world.tasks:
        tasks_by_project.setdefault(task.project_id, []).append(task)

    for _ in range(world.scale.calendar_events):
        organization = rng.pick(world.organizations)
        members = world.users_by_org.get(organization.id, [])
        projects = projects_by_org.get(organization.id, [])
        category = rng.weighted(catalog.EVENT_CATEGORIES)

        # Half in the recent past, half ahead — a calendar that only looks
        # backwards has nothing to remind anyone about.
        starts = rng.business_hour(
            rng.recent(days=45) if rng.chance(0.5) else rng.ahead(days_min=0, days_max=60)
        )
        all_day = category == "HOLIDAY" or rng.chance(0.1)
        ends = (
            starts + timedelta(days=1) if all_day
            else starts + timedelta(minutes=rng.pick((15, 30, 45, 60, 90, 120, 240)))
        )

        project = rng.pick(projects) if projects and rng.chance(0.55) else None
        tasks = tasks_by_project.get(project.id, []) if project else []
        attendees = rng.sample(members, rng.integer(1, min(8, len(members)))) if members else []

        recurring = rng.chance(0.22)
        world.calendar_events.append(
            CalendarEvent(
                id=rng.uuid(),
                title=rng.pick(catalog.EVENT_TITLES),
                description=rng.maybe("Agenda and prior notes are linked from the project page.", 0.5),
                category=category,
                status=rng.weighted(catalog.EVENT_STATUSES),
                location=rng.pick(catalog.MEETING_ROOMS),
                starts_at=starts,
                ends_at=ends,
                all_day=all_day,
                organizer_id=attendees[0].id if attendees else None,
                organization_id=organization.id,
                project_id=project.id if project else None,
                task_id=rng.pick(tasks).id if tasks and rng.chance(0.3) else None,
                participants=[
                    {
                        "user_id": str(person.id),
                        "name": person.full_name,
                        "email": person.email,
                        "response": rng.weighted(catalog.EVENT_RESPONSES),
                    }
                    for person in attendees
                ] or None,
                recurrence=(
                    {
                        "freq": rng.pick(vocabulary.EVENT_FREQUENCY),
                        "interval": rng.integer(1, 3),
                        "byday": rng.sample(("MO", "TU", "WE", "TH", "FR"), rng.integer(1, 3)),
                    }
                    if recurring else None
                ),
                # Materialised so a month view can range-scan instead of
                # expanding every series it might overlap.
                recurrence_until=rng.ahead(days_min=30, days_max=400) if recurring else None,
                reminder_minutes=rng.maybe(rng.pick((5, 10, 15, 30, 60)), 0.65),
                color=rng.pick(("#5b5bd6", "#0891b2", "#16a34a", "#ca8a04", "#dc2626")),
                created_at=rng.ago(days_min=1, days_max=200),
            )
        )
