"""The AI assistant (§41–46): conversations, streamed turns, Data-mode tools,: assistant data mode operators."""

from __future__ import annotations




def test_operator_and_field_resolution():
    from src.services.ai import filters as f
    from src.services.records.explorer import resources

    ticket = resources()["ticket"]
    fields = ticket.fields.by_name
    assert f.resolve_field("Due at", ticket).name == "due_at"
    assert f.resolve_field("SLA breached", ticket) is not None
    assert f.resolve_field("", ticket) is None and f.resolve_field("zzzz", ticket) is None
    assert f.resolve_operator("over", fields["reopen_count"], 1) == "gt"
    assert f.resolve_operator("contains", fields["status"], 2) == "in"
    assert f.resolve_operator("before", fields["status"], 1) is None
    assert f.resolve_operator("in", fields["due_at"], 2) == "eq"
    assert f.resolve_operator("not_in", fields["sla_breached"], 2) == "ne"
    assert f.resolve_operator("explode", fields["status"], 1) is None
    text = f.field_catalogue(ticket)
    assert "status (Status; enum; one of OPEN" in text and "refers to a user" in text
    tree = f.heuristic_tree("nothing in particular", ticket, principal=None)
    assert tree["children1"] == []
