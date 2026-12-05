"""Permissions, limits, columns and the checks organizations and departments share."""

from __future__ import annotations

import re
from typing import Any

from sqlalchemy import Select, select

from src.core import vocabulary
from src.core.http.errors import ValidationError
from src.core.data.query import Field, FieldSet

#: Reading the structure. The same permission the directory needs: where
#: somebody sits is directory information.
VIEW_PERMISSION = "users.view"


#: Changing it — the tenants, their departments and their teams.
MANAGE_PERMISSION = "orgs.manage"


#: How deep the department tree may go.
#:
#: Not a technical limit but a legibility one: four levels of nesting is
#: already a structure nobody can hold in their head, and the indentation runs
#: out of horizontal room before the data runs out of depth.
MAX_DEPTH = 4


_CODE = re.compile(r"^[A-Z0-9][A-Z0-9\-]{1,31}$")


_NAME = re.compile(r"^[\w][\w \-&'/().—]{1,119}$", re.UNICODE)


def _fields() -> FieldSet:
    """Built lazily so importing this module does not pull the models at boot."""
    from src.models.identity import Organization

    return FieldSet(
        Field("name", Organization.name, searchable=True),
        Field("slug", Organization.slug, searchable=True),
        Field("legal_name", Organization.legal_name, searchable=True, label="Legal name"),
        Field("industry", Organization.industry, kind="enum", facet=True),
        Field("tier", Organization.tier, kind="enum", facet=True, choices=vocabulary.ORG_TIER),
        Field("status", Organization.status, kind="enum", facet=True,
              choices=vocabulary.ORG_STATUS),
        Field("city", Organization.city, kind="enum", facet=True),
        Field("country", Organization.country, kind="enum", facet=True),
        Field("employee_count", Organization.employee_count, kind="number",
              label="Employees"),
        Field("created_at", Organization.created_at, kind="datetime", label="Created"),
        Field("id", Organization.id, kind="uuid", label="Organization ID"),
    )


DEFAULT_COLUMNS = ("name", "tier", "industry", "country", "people")


def _statement() -> Select:
    from src.models.identity import Organization

    return select(Organization).where(Organization.deleted_at.is_(None))


def _checked_name(value: Any, *, what: str = "name") -> str:
    name = str(value or "").strip()
    if not _NAME.match(name):
        raise ValidationError(
            f"A {what} needs 2 to 120 characters, starting with a letter or digit.",
            details={"value": name},
        )
    return name


def _checked_code(value: Any) -> str:
    """A department code, upper-cased.

    Upper-cased rather than refused for being lower: `eng` and `ENG` are the
    same code to everybody except a string comparison, and a screen that
    refused one of them would be enforcing a rule nobody can see.
    """
    code = str(value or "").strip().upper()
    if not _CODE.match(code):
        raise ValidationError(
            "A department code is 2 to 32 characters: letters, digits and dashes.",
            details={"value": code},
        )
    return code


def _slug(name: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return cleaned or "organization"
