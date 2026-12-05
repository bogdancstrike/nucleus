"""Suggesting which file column fills which field."""

from __future__ import annotations

from src.core.files.importer.sheets import _NOISE, Column


def suggest(columns: tuple[Column, ...], fields: dict[str, str]) -> dict[str, str]:
    """A proposed column → field mapping, for the person to confirm.

    Matched on the *normalised* name, so `Account Manager`, `account_manager`
    and `ACCOUNT-MANAGER` all find `account_manager_id`. A suggestion and not a
    decision: the wizard's mapping step exists because the guess is sometimes
    wrong, and an import that mapped silently would write the wrong column into
    the wrong field with no step at which anybody could notice.

    `fields` is `{field name: field label}` — both are matched, because an
    export from another system is as likely to be headed "Due date" as
    `due_date`.
    """
    by_normal: dict[str, str] = {}
    for name, label in fields.items():
        by_normal.setdefault(_normal(name), name)
        by_normal.setdefault(_normal(label), name)
        # `assignee` for `assignee_id`: a foreign key's column name carries a
        # suffix the file's author had no reason to write.
        if name.endswith("_id"):
            by_normal.setdefault(_normal(name[:-3]), name)
            by_normal.setdefault(_normal(label.removesuffix(" ID")), name)

    mapping: dict[str, str] = {}
    taken: set[str] = set()
    for column in columns:
        target = by_normal.get(_normal(column.name))
        # One field per column and one column per field: two columns mapped to
        # `name` would make the second silently win, which is the kind of thing
        # nobody sees until the records are wrong.
        if target and target not in taken:
            mapping[column.name] = target
            taken.add(target)
    return mapping


def _normal(name: str) -> str:
    return _NOISE.sub("", str(name).strip().lower())
