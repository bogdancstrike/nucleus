"""The mailbox (§14–§16): mail access thread."""

from __future__ import annotations

from tests.mail_support import (  # noqa: F401
    MESSAGES,
    THREADS,
    _authenticate,
    _compose,
    _folder,
    _inbox_thread,
    pytestmark,
)


def test_opening_a_thread_marks_it_read_and_the_count_follows(client, monkeypatch):
    """Honest rather than clever: those messages *were* on screen."""
    headers = _authenticate(monkeypatch)
    unread = _inbox_thread(client, headers, subject="Mail test — unread", unread=True)
    assert unread["unread_count"] > 0
    listing = client.get(THREADS, headers=headers).get_json()

    opened = client.get(f"{THREADS}/{unread['id']}", headers=headers).get_json()
    assert opened["unread_count"] == 0
    assert all(message["is_read"] for message in opened["messages"])

    # And the folder count moved with it, because it is a fact about rows.
    after = client.get(THREADS, headers=headers).get_json()
    assert _folder(after, unread["folder"])["unread"] < _folder(
        listing, unread["folder"]
    )["unread"]


def test_a_thread_can_be_looked_at_without_marking_it_read(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    unread = _inbox_thread(client, headers, subject="Mail test — peeked", unread=True)

    peeked = client.get(f"{THREADS}/{unread['id']}?peek=1", headers=headers).get_json()
    assert peeked["unread_count"] == unread["unread_count"]


def test_a_thread_carries_its_messages_oldest_first(client, monkeypatch):
    headers = _authenticate(monkeypatch)
    thread = _compose(client, headers, subject="Mail test — ordered", send=True)
    for index in range(2):
        thread = client.post(
            MESSAGES,
            json={"thread_id": thread["id"], "body": f"Reply {index}.",
                  "to": ["someone@example.com"], "send": True},
            headers=headers,
        ).get_json()

    opened = client.get(f"{THREADS}/{thread['id']}", headers=headers).get_json()
    stamps = [item["sent_at"] for item in opened["messages"] if item["sent_at"]]
    assert len(stamps) == 3
    assert stamps == sorted(stamps), "a conversation reads in the order it happened"
