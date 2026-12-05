"""Seeding groups and security events."""

from __future__ import annotations

from src.seed import catalog
from src.seed.support import slugify
from src.seed.world import World
from src.seed.identity.teams import AVATAR_COLORS


def _groups(world: World) -> None:
    from src.models.identity import Group

    rng = world.rng.derive("groups")
    for name, kind, permissions in catalog.GROUPS:
        world.groups.append(
            Group(
                id=rng.uuid(),
                name=name,
                slug=slugify(name),
                description=f"{name} — additive permissions on top of the member's role.",
                kind=kind,
                permissions=list(permissions),
                organization_id=world.organizations[0].id if world.organizations else None,
                color=rng.pick(AVATAR_COLORS),
                created_at=rng.ago(days_min=60, days_max=900),
            )
        )


def _security_events(world: World) -> None:
    from src.models.identity import SecurityEvent

    rng = world.rng.derive("security")
    for _ in range(world.scale.security_events):
        user = rng.pick(world.users)
        kind, severity, title = rng.pick(catalog.SECURITY_EVENT_KINDS)
        world.security_events.append(
            SecurityEvent(
                id=rng.uuid(),
                user_id=user.id,
                kind=kind,
                severity=severity,
                title=title,
                description=f"{title} for {user.full_name} ({user.email}).",
                ip_address=f"{rng.integer(10, 213)}.{rng.integer(0, 255)}.{rng.integer(0, 255)}.{rng.integer(1, 254)}",
                # Critical events are the ones most likely still open, which is
                # what makes the alert strip on the dashboard non-empty.
                resolved=rng.chance(0.3 if severity == "CRITICAL" else 0.78),
                created_at=rng.recent(days=150),
                metadata_json={"source": rng.pick(("keycloak", "platform", "gateway"))},
            )
        )
