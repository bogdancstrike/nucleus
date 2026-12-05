"""Removing the sample records again, unless something now refers to them."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from src.core.utils.clock import now
from src.core.http.errors import NotFoundError
from src.models.personal.onboarding import SampleRecord
from src.services.platform.onboarding.steps import SAMPLE_PERMISSION
from src.services.platform.onboarding.sample_data import AREAS, samples


def remove(session, area: str, *, principal) -> dict[str, Any]:
    """Delete exactly the records a load created — nothing else."""
    from src.services.records.explorer import resources

    principal.require(SAMPLE_PERMISSION)
    if area not in AREAS:
        raise NotFoundError("There is no sample data for that area.")
    tags = session.scalars(select(SampleRecord).where(SampleRecord.area == area)).all()
    sample_ids = set(session.scalars(select(SampleRecord.record_id)).all())
    removed = kept = 0
    for tag in tags:
        resource = resources().get(tag.resource_type)
        row = session.get(resource.model, uuid.UUID(tag.record_id)) if resource else None
        if row is not None:
            if _referenced(session, resource.model.__table__, row.id, sample_ids):
                # Something real now points at it (a real task in a sample
                # project, say). Deleting would null or break that reference,
                # which is touching real data — so it is hidden instead.
                row.deleted_at = now()
                kept += 1
            else:
                try:
                    with session.begin_nested():
                        session.delete(row)
                        session.flush()
                    removed += 1
                except IntegrityError:  # pragma: no cover - guarded by _referenced
                    row.deleted_at = now()
                    kept += 1
        session.delete(tag)
    session.flush()
    return {"area": area, "removed": removed, "hidden": kept, **samples(session, principal=principal)}


def _referenced(session, table, record_id, sample_ids: set[str]) -> bool:
    """Whether any row that is not itself sample data points at this record."""
    from sqlalchemy import column as sql_column
    from sqlalchemy import table as sql_table

    from src.models.base import Base

    for other in Base.metadata.sorted_tables:
        for key in other.foreign_keys:
            if key.column.table is not table:
                continue
            if "id" not in other.c:
                # An association row (no id of its own) is always real.
                link = sql_table(other.name, sql_column(key.parent.name))
                if session.execute(select(link.c[key.parent.name]).where(
                        link.c[key.parent.name] == record_id).limit(1)).first():
                    return True
                continue
            referrer = sql_table(other.name, sql_column(key.parent.name), sql_column("id"))
            ids = [str(value) for value in session.execute(
                select(referrer.c.id).where(referrer.c[key.parent.name] == record_id).limit(50)
            ).scalars()]
            if any(item not in sample_ids for item in ids):
                return True
    return False
