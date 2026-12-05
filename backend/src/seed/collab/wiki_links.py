"""The seeded wiki spaces and the links between their pages."""

from __future__ import annotations

from uuid import UUID


SPACES: tuple[tuple[str, str, str, str, str], ...] = (
    ("engineering", "Engineering", "🛠️", "#2457D6", "How we build, ship and run the platform."),
    ("operations", "Operations", "📦", "#B45309", "Support, escalation and the accounts we look after."),
    ("product", "Product", "📐", "#7C3AED", "Roadmaps, specs and retrospectives."),
)


def _links_for(session, page) -> None:
    from src.models.collaboration.wiki import DocLink
    from src.services.records.explorer import resource_for

    for block in page.blocks or []:
        if block.get("kind") != "record":
            continue
        resource = resource_for(block["resource_type"])
        record = session.get(resource.model, UUID(block["resource_id"]))
        if record is None:
            continue
        session.add(DocLink(page_id=page.id, resource_type=block["resource_type"],
                            resource_id=block["resource_id"], label=resource.label_for(record),
                            source="MENTION", created_by_id=page.created_by_id))
