"""Seeding the wiki: spaces and their pages."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from sqlalchemy import select

from src.core.utils.clock import now
from src.seed.collab.wiki_pages import _wiki_pages
from src.seed.collab.wiki_links import SPACES, _links_for


def seed_wiki(session, personas) -> dict[str, int]:
    from src.models.collaboration.wiki import DocPage, DocRevision, DocSpace
    from src.services.collaboration import docs

    moment = now()
    authors = [personas[key] for key in ("admin", "manager", "analyst", "operator") if key in personas]
    added = {"spaces": 0, "pages": 0}
    if not authors:
        return added
    docs.meetings_space(session, None)
    pages = _wiki_pages(session)
    for index, (key, name, icon, color, description) in enumerate(SPACES):
        space = session.scalars(select(DocSpace).where(DocSpace.key == key)).first()
        if space is None:
            space = DocSpace(key=key, name=name, icon=icon, color=color, description=description,
                             position=(index + 1) * 1024, created_by_id=authors[0].id,
                             created_at=moment - timedelta(days=40))
            session.add(space)
            session.flush()
            added["spaces"] += 1
        made: dict[str, Any] = {}
        for position, (title, page_icon, parent_title, raw_blocks) in enumerate(pages[key]):
            existing = session.scalars(
                select(DocPage).where(DocPage.space_id == space.id, DocPage.title == title,
                                      DocPage.deleted_at.is_(None))
            ).first()
            if existing is not None:
                made[title] = existing
                continue
            blocks = docs.clean_blocks(raw_blocks)
            author = authors[position % len(authors)]
            editor = authors[(position + 1) % len(authors)]
            created = moment - timedelta(days=30 - position * 3, hours=position)
            edited = moment - timedelta(days=max(0, 6 - position), hours=3 + position)
            parent = made.get(parent_title) if parent_title else None
            page = DocPage(
                space_id=space.id, parent_id=parent.id if parent else None, title=title, icon=page_icon,
                position=(position + 1) * 1024, blocks=blocks, plain_text=docs.plain_text(title, blocks),
                version=2, created_by_id=author.id, updated_by_id=editor.id,
                created_at=created, updated_at=edited,
            )
            session.add(page)
            session.flush()
            # Two versions: the first draft, a little shorter, then the edit.
            session.add(DocRevision(page_id=page.id, version=1, title=title, blocks=blocks[:-1] or blocks,
                                    note="Created", author_id=author.id, created_at=created))
            session.add(DocRevision(page_id=page.id, version=2, title=title, blocks=blocks,
                                    author_id=editor.id, created_at=edited))
            _links_for(session, page)
            made[title] = page
            added["pages"] += 1
    session.flush()
    return added
