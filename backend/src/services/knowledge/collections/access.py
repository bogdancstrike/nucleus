"""Limits, who sees a collection, and a collection as the API returns it."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import and_, select

from src.core import sharing
from src.core.http.errors import NotFoundError
from src.core.utils.pagination import parse_uuid

#: The feature name in the shared AI usage ledger.
FEATURE = "documents"


#: Asking needs the AI grant; building collections needs this one as well.
USE_PERMISSION = "ai.use"


MANAGE_PERMISSION = "knowledge.manage"


#: The polymorphic key collections are shared under in `resource_shares`.
KIND = "knowledge_collection"


#: The file-manager folder every collection's own folder sits in.
ROOT_FOLDER = "Knowledge"


#: Passages the model is given to answer from.
SOURCES = 8


#: Candidates each retriever contributes before fusion.
CANDIDATES = 24


#: Reciprocal-rank-fusion constant (the usual 60).
RRF_K = 60


#: Turns of the same conversation the model sees, for follow-ups.
HISTORY_TURNS = 3


#: The longest question accepted.
MAX_QUESTION = 2000


#: Documents one request may add.
MAX_ADD = 50


#: The largest file the converter reads (its own limit is 50 MB).
MAX_DOCUMENT_BYTES = 50 * 1024 * 1024


#: A document QUEUED or PARSING for longer than this is stalled, not busy.
STALL_MINUTES = 15


def _visible(principal):
    from src.models.content.knowledge import KnowledgeCollection

    return and_(
        KnowledgeCollection.deleted_at.is_(None),
        sharing.visibility(KnowledgeCollection, KIND, principal),
    )


def visible_ids(session, principal) -> list[UUID]:
    from src.models.content.knowledge import KnowledgeCollection

    return list(session.scalars(select(KnowledgeCollection.id).where(_visible(principal))).all())


def _collection(session, ident: Any, principal):
    from src.models.content.knowledge import KnowledgeCollection

    identifier = parse_uuid(ident, field="collection_id")
    row = session.scalars(
        select(KnowledgeCollection).where(KnowledgeCollection.id == identifier, _visible(principal))
    ).first()
    if row is None:
        # The same answer for "does not exist" and "not yours to see": telling
        # the two apart would tell somebody a private collection is there.
        raise NotFoundError("That collection does not exist.", details={"id": str(identifier)})
    return row


def _owned(session, ident: Any, principal):
    row = _collection(session, ident, principal)
    sharing.require_owner(row, principal, kind="collection")
    return row
