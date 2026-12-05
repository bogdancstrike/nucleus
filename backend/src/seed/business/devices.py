"""Seeding devices."""

from __future__ import annotations

from src.seed import catalog
from src.seed.world import World


def _devices(world: World) -> None:
    from src.models.business import Device

    rng = world.rng.derive("devices")
    regions_by_code = {region.code: region for region in world.regions}
    projects_by_org: dict = {}
    for project in world.projects:
        projects_by_org.setdefault(project.organization_id, []).append(project)

    for index in range(world.scale.devices):
        organization = rng.pick(world.organizations)
        members = world.users_by_org.get(organization.id, [])
        projects = projects_by_org.get(organization.id, [])
        kind = rng.weighted(catalog.DEVICE_KINDS)
        status = rng.weighted(catalog.DEVICE_STATUSES)
        manufacturer = rng.pick(catalog.DEVICE_MANUFACTURERS)
        city, _country, region_code = rng.pick(catalog.LOCATIONS)

        world.devices.append(
            Device(
                id=rng.uuid(),
                serial=f"{manufacturer[:3].upper()}-{rng.integer(100000, 999999)}-{index:04d}",
                name=f"{kind.title()} {city} {index + 1:03d}",
                kind=kind,
                model=f"{manufacturer} {rng.pick(('X', 'S', 'Pro', 'Edge'))}{rng.integer(1, 9)}00",
                manufacturer=manufacturer,
                status=status,
                firmware=f"{rng.integer(1, 6)}.{rng.integer(0, 20)}.{rng.integer(0, 30)}",
                ip_address=f"10.{rng.integer(0, 255)}.{rng.integer(0, 255)}.{rng.integer(1, 254)}",
                location=f"{city} — {rng.pick(('Warehouse', 'Plant', 'Depot', 'Office', 'Substation'))} {rng.integer(1, 9)}",
                organization_id=organization.id,
                region_id=regions_by_code[region_code].id,
                owner_id=rng.pick(members).id if members and rng.chance(0.7) else None,
                project_id=rng.pick(projects).id if projects and rng.chance(0.5) else None,
                # An offline device that reported thirty seconds ago is a
                # contradiction; the timestamp has to follow the status.
                last_seen_at=(
                    rng.recent(days=1) if status == "ONLINE"
                    else rng.ago(days_min=1, days_max=90)
                ),
                battery_percent=rng.maybe(rng.integer(2, 100), 0.72),
                signal_strength=rng.maybe(rng.integer(-110, -40), 0.8),
                uptime_hours=rng.integer(0, 26_000),
                error_count=rng.weighted(((0, 0.55), (rng.integer(1, 9), 0.3), (rng.integer(10, 400), 0.15))),
                warranty_until=rng.maybe(rng.ahead(days_min=1, days_max=1_400), 0.8),
                created_at=rng.ago(days_min=20, days_max=1_500),
                metadata_json={"firmware_channel": rng.pick(("stable", "beta"))},
            )
        )
