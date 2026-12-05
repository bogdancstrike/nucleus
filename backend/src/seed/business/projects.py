"""Seeding projects."""

from __future__ import annotations

from datetime import timedelta

from src.seed import catalog
from src.seed.support import reference
from src.seed.world import World


def _projects(world: World) -> None:
    from src.models.business import Project

    rng = world.rng.derive("projects")
    regions_by_code = {region.code: region for region in world.regions}
    customers_by_org: dict = {}
    for customer in world.customers:
        customers_by_org.setdefault(customer.organization_id, []).append(customer)

    departments_by_org: dict = {}
    for department in world.departments:
        departments_by_org.setdefault(department.organization_id, []).append(department)

    for index in range(world.scale.projects):
        organization = rng.pick(world.organizations)
        members = world.users_by_org.get(organization.id, [])
        customers = customers_by_org.get(organization.id, [])
        departments = departments_by_org.get(organization.id, [])
        status = rng.weighted(catalog.PROJECT_STATUSES)

        start = rng.ago(days_min=10, days_max=700)
        due = start + timedelta(days=rng.integer(45, 420))
        completed = None
        if status in ("COMPLETED", "ARCHIVED"):
            completed = rng.between(start, min(due, world.anchor))
        progress = {
            "COMPLETED": 100, "ARCHIVED": 100, "CANCELLED": rng.integer(5, 70),
            "PLANNING": rng.integer(0, 15), "ON_HOLD": rng.integer(10, 70),
        }.get(status, rng.integer(15, 95))

        budget = rng.money(20_000, 2_400_000, step=5_000)
        world.projects.append(
            Project(
                id=rng.uuid(),
                code=reference("PRJ", index + 1, width=4),
                name=f"{rng.pick(catalog.PROJECT_ADJECTIVES)} {rng.pick(catalog.PROJECT_SUBJECTS)}",
                description=(
                    "Programme of work covering discovery, delivery and rollout, "
                    "with a phased migration and a fallback plan for each stage."
                ),
                status=status,
                phase=(
                    "CLOSURE" if status in ("COMPLETED", "ARCHIVED")
                    else rng.pick(catalog.PROJECT_PHASES)
                ),
                priority=rng.weighted(catalog.PRIORITIES),
                health=(
                    "ON_TRACK" if status in ("COMPLETED", "ARCHIVED")
                    else rng.weighted(catalog.PROJECT_HEALTH)
                ),
                organization_id=organization.id,
                department_id=rng.pick(departments).id if departments else None,
                owner_id=rng.pick(members).id if members else None,
                customer_id=rng.pick(customers).id if customers and rng.chance(0.7) else None,
                region_id=regions_by_code[rng.pick(catalog.LOCATIONS)[2]].id,
                start_date=start,
                due_date=due,
                completed_at=completed,
                budget=budget,
                # Overspend on a minority, because "spent vs budget" is only a
                # useful chart when some bars cross the line.
                spent=round(budget * (rng.decimal(0.05, 1.25) if rng.chance(0.25) else rng.decimal(0.05, 0.95)), 2),
                currency=rng.pick(catalog.ORDER_CURRENCIES),
                progress=progress,
                color=rng.pick(("#5b5bd6", "#0891b2", "#16a34a", "#ca8a04", "#dc2626", "#7c3aed")),
                created_at=start,
                metadata_json={"methodology": rng.pick(("Agile", "Waterfall", "Hybrid"))},
            )
        )
