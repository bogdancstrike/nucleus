"""Repairing tags and favourites."""

from __future__ import annotations


def sync_tags(session) -> dict[str, int]:
    """Make each record's `tags` array agree with its links (§37).

    There were two stores for one fact, and nothing kept them in step: 44 tasks
    carried a `tags` array and 28 had `tag_links` rows, with no reason to think
    the two sets agreed. The same shape as the favourites defect, found the
    same way — by building the page that reads the data.

    `services/tags` now treats the *links* as the truth and the array as a
    derived cache with one writer. This is the repair that brings an existing
    database up to that: it rewrites the array of every record that has links,
    and *clears* it on every record that has an array and no links — because a
    string left behind after the link went is exactly the stale value the
    single-writer rule exists to prevent.

    Idempotent: a record already in step is written the same value.
    """
    from sqlalchemy import func
    from sqlalchemy import select as _select

    from src.models.content import Tag, TagLink
    from src.services.records.explorer import resources as _resources
    from src.services.records.tags import _resync

    rewritten = 0
    cleared = 0
    recounted = 0

    # Every record that has at least one link, by dataset.
    linked: dict[str, set[str]] = {}
    for resource_type, resource_id in session.execute(
        _select(TagLink.resource_type, TagLink.resource_id).distinct()
    ).all():
        linked.setdefault(str(resource_type), set()).add(str(resource_id))

    catalogue = _resources()
    for resource_type, ids in linked.items():
        if resource_type not in catalogue:
            continue
        for resource_id in ids:
            _resync(session, resource_type, resource_id)
            rewritten += 1

    # And the other direction: an array with no links behind it.
    for key, resource in catalogue.items():
        model = resource.model
        if not hasattr(model, "tags"):
            continue
        rows = session.scalars(
            _select(model).where(model.tags.isnot(None))
        ).unique().all()
        for row in rows:
            if str(row.id) in linked.get(key, set()):
                continue
            if row.tags:
                row.tags = None
                cleared += 1

    # The usage counts are the third derived value here, and the manager sorts
    # by them — a count that drifted would put the wrong tags at the top.
    for tag in session.scalars(_select(Tag)).all():
        wanted = int(
            session.scalar(
                _select(func.count()).select_from(TagLink).where(TagLink.tag_id == tag.id)
            )
            or 0
        )
        if tag.usage_count != wanted:
            tag.usage_count = wanted
            recounted += 1

    session.flush()
    return {"rewritten": rewritten, "cleared": cleared, "recounted": recounted}
