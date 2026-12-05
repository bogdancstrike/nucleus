"""Seeding favourites across bookmarkable records."""

from __future__ import annotations

from src.seed.personal.saved_searches import _audience
from src.seed.world import World


def _favorites(world: World) -> None:
    from src.models.personal import Favorite

    rng = world.rng.derive("favorites")
    audience = _audience(world)
    targets = _bookmarkable(world)
    if not audience or not targets:
        return

    # (user, resource_type, resource_id) is unique, so pairs are tracked.
    seen: set[tuple] = set()
    attempts = 0
    positions: dict = {}

    # Grouped by kind and drawn round-robin, so a bookmark list demonstrates
    # *several* kinds. A flat uniform draw is dominated by whatever the seed
    # made most of — tasks and tickets — and would leave the page showing
    # eleven tickets and nothing else, which demonstrates a list rather than a
    # shortcut bar. Reports and saved searches in particular are the two the
    # old design could not put here at all (§38).
    by_kind: dict[str, list] = {}
    for target in targets:
        by_kind.setdefault(target[0], []).append(target)
    kinds = sorted(by_kind)

    while len(world.favorites) < world.scale.favorites and attempts < world.scale.favorites * 6:
        attempts += 1
        user = rng.pick(audience)
        kind = kinds[attempts % len(kinds)]
        resource_type, resource_id, label, url, icon = rng.pick(by_kind[kind])
        key = (user.id, resource_type, str(resource_id))
        if key in seen:
            continue
        seen.add(key)
        position = positions.get(user.id, 0)
        positions[user.id] = position + 1
        world.favorites.append(
            Favorite(
                id=rng.uuid(),
                user_id=user.id,
                resource_type=resource_type,
                resource_id=str(resource_id),
                label=label[:240],
                url=url,
                icon=icon,
                position=position,
                created_at=rng.recent(days=180),
            )
        )


def _bookmarkable(world: World) -> list[tuple[str, object, str, str, str]]:
    """Everything a user can pin or revisit, with the route that opens it."""
    out: list[tuple[str, object, str, str, str]] = []
    for project in world.projects:
        out.append(("project", project.id, project.name, f"/projects/{project.id}", "folder"))
    for task in world.tasks:
        out.append(("task", task.id, task.title, f"/tasks/{task.id}", "check-square"))
    for ticket in world.tickets:
        out.append(("ticket", ticket.id, ticket.subject, f"/tickets/{ticket.id}", "life-buoy"))
    for customer in world.customers:
        out.append(("customer", customer.id, customer.name, f"/customers/{customer.id}", "building"))
    for order in world.orders:
        out.append(("order", order.id, order.reference, f"/orders/{order.id}", "shopping-cart"))
    for report in world.reports:
        out.append(("report", report.id, report.name, f"/reports/{report.id}", "bar-chart"))
    for search in world.saved_searches:
        out.append(("saved_search", search.id, search.name, f"/search/saved/{search.id}", "search"))
    return out
