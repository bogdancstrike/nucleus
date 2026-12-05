"""Repairs for content: files and folders, exports and imports, mailboxes, collaboration, knowledge, tags.

Each is idempotent: it adds what a database seeded before the feature is missing."""

from __future__ import annotations

from src.core.data.db import session_scope
from src.seed import runner


def sync_files(args, engine) -> int:
    """--sync-files."""
    # A file manager whose every download fails is not a demonstration of
    # a file manager. Idempotent, so this also repairs a database seeded
    # before object storage existed.
    with session_scope() as session:
        result = runner.sync_files(session)
    print(
        f"{result['written']} objects written "
        f"({result['upgraded']} placeholder image(s) replaced), "
        f"{result['already_present']} already there"
    )
    return 0


def sync_folders(args, engine) -> int:
    """--sync-folders."""
    from src.seed.content import dedupe_folders

    with session_scope() as session:
        result = dedupe_folders(session)
    print(f"{result['renamed']} folders renamed")
    return 0


def sync_exports(args, engine) -> int:
    """--sync-exports."""
    # A seeded export used to claim `{"rows": 184203, "artifact": …}` for a
    # file nobody had written. This produces the file and makes the counts
    # describe it. Idempotent.
    with session_scope() as session:
        result = runner.sync_exports(session)
    print(
        f"{result['written']} export files written "
        f"({result['guaranteed']} for personas who had none), "
        f"{result['corrected']} row(s) corrected, "
        f"{result['renamed']} renamed, "
        f"{result['already_present']} already there"
    )
    if result["unreadable"]:
        print(f"  ! {result['unreadable']} export(s) name a query that cannot be read")
    return 0


def sync_imports(args, engine) -> int:
    """--sync-imports."""
    # A seeded import run used to claim counts that could not all be true
    # and a mapping onto fields its target does not have. Idempotent.
    with session_scope() as session:
        result = runner.sync_imports(session)
    print(
        f"{result['repaired']} import run(s) repaired "
        f"({result['staged']} hold their file, {result['cleared']} error lists rebuilt), "
        f"{result['already_true']} already true"
    )
    if result["unreadable"]:
        print(f"  ! {result['unreadable']} run(s) name a dataset that cannot be imported into")
    return 0


def sync_mailboxes(args, engine) -> int:
    """--sync-mailboxes."""
    # The mailbox generator's folder draw is random and left the
    # administrator's inbox empty at the small scale — an empty inbox on a
    # demo reads as a broken feature. Additive and idempotent: it counts
    # what is there and only inserts what is missing.
    with session_scope() as session:
        result = runner.sync_mailboxes(session)
    print(
        f"{result['added']} thread(s) added across {result['personas']} persona(s)"
        if result["added"]
        else "every persona already has an inbox"
    )
    return 0


def sync_collab(args, engine) -> int:
    """--sync-collab."""
    # Additive and by name: a channel, space or page somebody already has
    # (or has since edited) is left alone, so this is safe to run again.
    from src.seed import collab

    runner.bootstrap_schema(engine)
    with session_scope() as session:
        result = collab.seed(session)
    print(", ".join(f"{count} {name}" for name, count in result.items()) + " added")
    return 0


def sync_knowledge(args, engine) -> int:
    """--sync-knowledge."""
    # Additive: a collection already there (seeded or anybody's) is left alone.
    from src.seed import knowledge as knowledge_seed

    with session_scope() as session:
        result = knowledge_seed.seed(session)
    print(f"{result['collections']} collections and {result['documents']} documents added")
    return 0


def sync_tags(args, engine) -> int:
    """--sync-tags."""
    # The array is a *derived* cache of `tag_links` with one writer. This
    # brings a database that predates that rule into line: it rewrites the
    # array wherever there are links and clears it wherever there are not,
    # because a string left behind after its link went is the stale value
    # the single-writer rule exists to prevent. Idempotent.
    with session_scope() as session:
        result = runner.sync_tags(session)
    print(
        f"{result['rewritten']} record(s) rewritten from their links, "
        f"{result['cleared']} stale array(s) cleared, "
        f"{result['recounted']} usage count(s) corrected"
    )
    return 0
