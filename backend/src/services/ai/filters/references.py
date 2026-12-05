"""Resolving names in a filter to record ids: people, customers, projects."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import or_, select

from src.core.data.query import Field
from src.services.records import explorer


def _references(session, spec: Field, values: list[Any], *, principal) -> list[str]:
    """Ids for the people or records a question *named*."""
    target = explorer.references_of(spec)
    ids: list[str] = []
    for value in values:
        text = str(value).strip()
        if text.lower() in ("@me", "me", "myself", "mine", "i"):
            ids.append(str(principal.user_id))
            continue
        try:
            ids.append(str(uuid.UUID(text)))
            continue
        except ValueError:
            pass
        if not target or session is None:
            continue
        if target == "user":
            from src.models.identity import User

            rows = session.scalars(
                select(User.id).where(or_(User.full_name.ilike(f"%{text}%"), User.username.ilike(text),
                                          User.email.ilike(text))).limit(5)
            ).all()
        else:
            ref = explorer.resources().get(target)
            if ref is None or not principal.can(ref.permission):
                continue
            column = getattr(ref.model, ref.title_field, None)
            if column is None:
                continue
            exact = session.scalars(select(ref.model.id).where(column.ilike(text)).limit(5)).all()
            if exact:
                ids.extend(str(r) for r in exact)
                continue
            clauses = [column.ilike(f"%{text}%")]
            for extra in ("code", "reference", "name"):
                col = getattr(ref.model, extra, None)
                if col is not None and extra != ref.title_field:
                    clauses.append(col.ilike(text))
            rows = session.scalars(select(ref.model.id).where(or_(*clauses)).limit(5)).all()
        ids.extend(str(r) for r in rows)
    return list(dict.fromkeys(ids))
