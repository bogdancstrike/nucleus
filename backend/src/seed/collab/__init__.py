"""Collaboration seed (§47–49): channels with history, record threads, a wiki,
and meeting notes with action items."""

from __future__ import annotations

from src.core.utils.facade import lazy

__getattr__, __dir__, __all__ = lazy(__name__, {
    "script": ("PERSONAS", "CHANNELS", "Script", "SCRIPTS", "DIRECTS"),
    "script_people": ("ADMIN_READ_MINUTES_AGO", "_people", "_who", "_comment"),
    "chat": ("seed_chat", "_t", "_first"),
    "threads": ("seed_threads",),
    "wiki_pages": ("_wiki_pages",),
    "wiki_links": ("SPACES", "_links_for"),
    "meetings": ("ACTIONS", "NOTES", "seed_meetings", "seed"),
    "wiki_spaces": ("seed_wiki",),
})
