"""Reading statements: which table a statement writes, and the SELECT that captures its rows first."""

from __future__ import annotations

import re


def _same_database(url_a, url_b) -> bool:
    if url_a is None or url_b is None:
        return False
    return (url_a.host, url_a.port, url_a.database) == (url_b.host, url_b.port, url_b.database)


def _bound_key(table, params) -> tuple | None:
    columns = list(table.primary_key.columns)
    if not columns or not isinstance(params, dict):
        return None
    try:
        return tuple(params[column.key] for column in columns)
    except KeyError:
        return None


def _top_level(sql: str, word: str, start: int = 0) -> int:
    """Index of ` word ` outside parentheses and quotes, or -1."""
    depth, quote, i, needle, n = 0, None, start, f" {word} ", len(sql)
    upper = sql.upper()
    while i < n:
        ch = sql[i]
        if quote:
            if ch == quote:
                quote = None
        elif ch in ("'", '"'):
            quote = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif depth == 0 and upper.startswith(needle, i):
            return i
        i += 1
    return -1


_DELETE = re.compile(r"^\s*DELETE\s+FROM\s+(\"[^\"]+\"|[\w.]+)", re.I | re.S)


_UPDATE = re.compile(r"^\s*UPDATE\s+(\"[^\"]+\"|[\w.]+)\s+SET\s", re.I | re.S)


def _select_for(statement: str, kind: str) -> tuple[str, str] | None:
    """`SELECT row_to_json(t.*)` over the rows an UPDATE/DELETE will touch."""
    sql = " ".join(statement.split())
    match = (_DELETE if kind == "DELETE" else _UPDATE).match(sql)
    if not match or ";" in sql:
        return None
    table = match.group(1)
    where = _top_level(sql, "WHERE", match.end() - 1)
    tail = sql[where + 7:] if where >= 0 else ""
    returning = _top_level(" " + tail, "RETURNING")
    if returning >= 0:
        tail = tail[: returning - 1]
    if kind == "DELETE":
        middle = sql[match.end():where if where >= 0 else len(sql)]
        using = _top_level(middle + " ", "USING")
        sources = table + ((", " + middle[using + 7:].strip()) if using >= 0 else "")
    else:
        # UPDATE … SET … FROM other WHERE …: not worth reading; skip it.
        if _top_level(sql[match.end() - 1:where if where >= 0 else len(sql)] + " ", "FROM") >= 0:
            return None
        sources = table
    condition = f" WHERE {tail}" if where >= 0 else ""
    return table, f"SELECT DISTINCT row_to_json({table}.*)::text FROM {sources}{condition}"
