"""Export references and the human line describing one."""

from __future__ import annotations

from typing import Any

from sqlalchemy import func, select

from src.core.utils.clock import iso, now
from src.models.platform import BackgroundJob


#: The prefix an export's human identifier carries. `EXP-000123` rather than
#: the `JOB-` the seeded queue uses, because an export is the one job kind
#: somebody quotes back at you ("I downloaded EXP-000012 and it was empty").
REFERENCE_PREFIX = "EXP"


def _reference(session) -> str:
    """The next `EXP-000123`, from `MAX(reference)` as `core/utils/naming` prescribes.

    One index scan rather than a count of the table, which is why the padding
    is fixed width. The retry loop is for the race between two people pressing
    the button in the same instant: `reference` is unique in the schema, so the
    alternative to retrying is a 500.
    """
    from src.core.utils.naming import identifier, sequence_of

    latest = session.scalar(
        select(func.max(BackgroundJob.reference)).where(
            BackgroundJob.reference.like(f"{REFERENCE_PREFIX}-%")
        )
    )
    number = sequence_of(latest, prefix=REFERENCE_PREFIX) + 1
    candidate = identifier(REFERENCE_PREFIX, number, width=6)
    while session.scalar(select(BackgroundJob.id).where(BackgroundJob.reference == candidate)):
        number += 1
        candidate = identifier(REFERENCE_PREFIX, number, width=6)
    return candidate


def _line(message: str, detail: str = "", *, level: str = "INFO") -> dict[str, Any]:
    return {
        "at": iso(now()),
        "level": level,
        "message": f"{message}: {detail}" if detail else message,
    }
