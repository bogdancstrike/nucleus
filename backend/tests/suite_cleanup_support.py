"""Shared fixtures and helpers for the suite cleanup tests."""

from __future__ import annotations




def _tag(slug: str):
    from src.models import Tag

    return Tag(name=slug, slug=slug, category="GENERAL")


def _value(engine, sql: str, **params):
    from sqlalchemy import text

    with engine.begin() as connection:
        return connection.execute(text(sql), params).scalar()
