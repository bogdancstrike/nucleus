"""Log permissions, columns, severity filters and retention."""

from __future__ import annotations


from sqlalchemy import Select

from src.core import vocabulary
from src.core.http.errors import ValidationError

#: Reading the logs is its own privilege and a narrow one: a log line names an
#: address, a user id and whatever a failure said, so this is not something
#: everybody who may see the health page should hold.
PERMISSION = "logs.view"


#: How many sibling lines one entry's detail carries. A correlation id on a
#: slow page can gather dozens of requests; twenty is enough to see the shape
#: of what happened and few enough to render in a pane.
MAX_RELATED = 20


#: The most a single tail poll returns. A client that has been paused for an
#: hour asks for everything since its last id, and the honest answer is "here
#: is the newest page and there are more" rather than a response that takes a
#: minute to build.
MAX_TAIL = 200


def _at_least(level: str) -> tuple[str, ...]:
    """`level` and everything worse than it.

    A slice of the vocabulary rather than a second ordering, so a level added
    there is ranked by where it was put. An unknown level is refused with the
    known ones named — silently returning nothing would read as "no errors".
    """
    try:
        index = vocabulary.LOG_LEVEL.index(level)
    except ValueError:
        raise ValidationError(
            f"{level!r} is not a log level.",
            details={"value": level, "allowed": list(vocabulary.LOG_LEVEL)},
        ) from None
    return vocabulary.LOG_LEVEL[index:]


def _apply_severity(statement: Select, args) -> Select:
    """Honour `min_level`, the one filter `apply_filters` cannot express."""
    from src.models.platform import SystemLog

    minimum = (args.get("min_level") or "").strip().upper()
    if not minimum:
        return statement
    return statement.where(SystemLog.level.in_(_at_least(minimum)))
