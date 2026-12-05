"""How a search term scores against a dataset's fields, as one SQL statement."""

from __future__ import annotations

from sqlalchemy import Select, String, case, cast, func, literal, or_, select

from src.services.records.explorer import Resource


#: How well the value matched, highest first. Ordering these by strength rather
#: than by field means "TSK-00042" outranks a task whose description mentions it.
EXACT, PREFIX, CONTAINS = 100, 60, 30


#: Fields earlier in a resource's declaration are the ones it leads with — a
#: reference or a name — so a match there is worth more than one further down.
FIELD_WEIGHT_STEP = 4


def _score(spec, term: str, position: int):
    """A CASE expression scoring one field's match, computed by PostgreSQL."""
    column = func.lower(func.coalesce(spec.expression, ""))
    needle = term.lower()
    weight = max(0, 12 - position * FIELD_WEIGHT_STEP)
    return case(
        (column == needle, EXACT + weight),
        (column.like(f"{needle}%"), PREFIX + weight),
        (column.like(f"%{needle}%"), CONTAINS + weight),
        else_=0,
    )


def _statement(resource: Resource, term: str) -> Select:
    """Rows of one resource that match, with their score and why they matched."""
    searchable = resource.fields.searchable
    scores = [_score(spec, term, index) for index, spec in enumerate(searchable)]
    # `greatest` and not a sum: a row matching three fields weakly is not a
    # better answer than one matching its reference exactly.
    relevance = func.greatest(*scores) if len(scores) > 1 else scores[0]

    # Which field earned that score, and what it holds. Without this a result
    # can be top of the list for a reason the reader cannot see — the match is
    # in a description that is not one of the two columns shown.
    matched_field = case(
        *((score == relevance, literal(spec.name)) for score, spec in zip(scores, searchable)),
        else_=literal(""),
    )
    matched_value = case(
        *(
            (score == relevance, func.coalesce(cast(spec.expression, String), ""))
            for score, spec in zip(scores, searchable)
        ),
        else_=literal(""),
    )

    label = resource.fields.by_name[resource.default_columns[0]]
    summary = resource.fields.by_name.get(
        resource.default_columns[1] if len(resource.default_columns) > 1 else label.name
    )

    statement = select(
        resource.model.id.label("id"),
        func.coalesce(label.expression, "").label("label"),
        func.coalesce(summary.expression, "").label("summary"),
        relevance.label("score"),
        matched_field.label("matched_field"),
        matched_value.label("matched_value"),
        literal(resource.key).label("resource_type"),
    ).where(or_(*(spec.expression.ilike(f"%{term}%") for spec in searchable)))

    deleted = getattr(resource.model, "deleted_at", None)
    if deleted is not None:
        statement = statement.where(deleted.is_(None))
    return statement.order_by(relevance.desc(), label.expression.asc())
