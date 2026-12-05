"""What can be commented on, and who may."""

from __future__ import annotations

import re

from src.services.collaboration.comments.commentable import (
    Commentable,
    _calendar_event,
    _chat_channel,
    _kanban_card,
)


#: Long enough for a paragraph of context, short enough that the column stays
#: a comment rather than a document. Documents have their own module (§20).
MAX_BODY = 4000


#: How many are returned at once. A conversation longer than this is one
#: nobody reads to the end anyway, and the count says how many there are.
PAGE = 200


#: `@Ada Administrator` — the display name, because that is what a person
#: types. Resolution to ids happens against the directory below.
_MENTION = re.compile(r"@([\w][\w'’.\-]*(?:\s+[\w][\w'’.\-]*)?)")


#: The things that are commentable *without* being explorer resources.
#:
#: Everything absent from here is resolved through the explorer declarations,
#: which is where the great majority live.
COMMENTABLE: dict[str, Commentable] = {
    "kanban_card": _kanban_card(),
    "calendar_event": _calendar_event(),
    "chat_channel": _chat_channel(),
}


#: The reactions offered. Free text would be a vector for anything at all in a
#: JSON key; a short list is also what makes the picker one tap.
REACTIONS: tuple[str, ...] = (
    "👍", "❤️", "🎉", "😄", "👀", "🚀", "✅", "🙏", "🔥", "😮", "😢", "👏",
)


#: How many files one message may carry.
MAX_ATTACHMENTS = 8


#: Where a record's page lives, for a mention notification's link.
_RECORD_PATHS = {
    "task": "/tasks", "project": "/projects", "customer": "/customers",
    "order": "/orders", "ticket": "/tickets", "device": "/devices",
}
