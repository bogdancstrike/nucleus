"""The AI dashboard widgets: their kinds and config, the briefing, and the composed chart."""

from __future__ import annotations

import pytest

from src.core import llm
from src.core.http.errors import ValidationError
from src.services.ai import widgets
from src.services.analytics import dashboards
from src.services.analytics.dashboards.widget_ai import clean_ai_config
from tests.assistant_support import BASE, _auth, _fake_model, _script  # noqa: F401 - fixture

FACTS = [{"title": "Orders by channel", "kind": "BAR_CHART", "description": "Orders by channel",
          "rows": [{"label": "web", "values": {"count": 50}}, {"label": "phone", "values": {"count": 7}}], "total": 57},
         {"title": "Revenue", "kind": "KPI", "total": 1200.5, "rows": []}]


class _P:
    user_id = "u-1"
    full_name = "Ana"

    def __init__(self, can=True):
        self._can = can

    def can(self, permission):
        return self._can


def test_ai_kinds_are_offered_with_the_assistant_and_keep_only_their_texts():
    assert dashboards.AI_KINDS <= dashboards.WIDGET_KINDS and not dashboards.AI_KINDS & dashboards.DATASET_KINDS
    assert dashboards.AI_KINDS <= dashboards._offerable(_P(True))
    assert not dashboards.AI_KINDS & dashboards._offerable(_P(False))
    assert clean_ai_config({"prompt": "  x " * 400, "program": "root = Stack([])", "junk": 1}, kind="AI_CHART",
                           principal=_P())["prompt"].startswith("x")
    assert clean_ai_config({"focus": "", "other": "y"}, kind="AI_BRIEF", principal=_P()) == {}
    with pytest.raises(ValidationError):
        clean_ai_config({}, kind="AI_ASK", principal=_P(False))
    with pytest.raises(ValidationError):
        clean_ai_config({"entity": "order"}, kind="AI_ASK", principal=_P())


def test_facts_are_bounded_and_checked():
    cleaned = widgets.clean_facts([*FACTS, "junk", {"rows": [{"label": "a", "values": {"n": True, "m": 2}}]}])
    assert len(cleaned) == 3 and cleaned[2]["rows"][0]["values"] == {"n": None, "m": 2}
    for bad in (None, [], ["x"]):
        with pytest.raises(ValidationError):
            widgets.clean_facts(bad)


def _down(*_):
    raise llm.LlmError("LLM_UNAVAILABLE", "down")


def test_a_briefing_is_written_cached_and_falls_back(client, monkeypatch):
    h = _auth(monkeypatch)
    fake = _script("**Web leads.**\n- web 50", _down)
    body = {"title": "Sales", "facts": FACTS, "focus": "channels"}
    first = client.post(f"{BASE}/widgets/brief", json=body, headers=h).get_json()
    assert first["text"].startswith("**Web leads") and first["source"] == "ai" and not first["cached"]
    assert "channels" in fake.calls[0]["messages"][0]["content"] and "web" in fake.calls[0]["messages"][1]["content"]
    again = client.post(f"{BASE}/widgets/brief", json=body, headers=h).get_json()
    assert again["cached"] and len(fake.calls) == 1
    fallback = client.post(f"{BASE}/widgets/brief", json={**body, "refresh": True}, headers=h).get_json()
    assert fallback["source"] == "fallback" and "web leads with 50" in fallback["text"]
    assert "1,200" in widgets.briefing._fallback(widgets.clean_facts([FACTS[1]]))
    assert "no numbers" in widgets.briefing._fallback([{"title": "x", "kind": "K", "total": None, "rows": []}])


def test_a_described_chart_is_composed_into_a_live_program(client, monkeypatch):
    h = _auth(monkeypatch)
    program = 'root = Stack([c])\nq = Query("run_analysis", {dataset: "order"}, {categories: [], series: []})\nc = BarChart("x", q.categories, q.series)'
    fake = _script(f"Here:\n```openui-lang\n{program}\n```", "Sorry, no.", program, _down)
    url = f"{BASE}/widgets/program"
    made = client.post(url, json={"prompt": "orders by channel"}, headers=h)
    assert made.status_code == 200 and made.get_json()["program"] == program
    system = fake.calls[0]["messages"][0]["content"]
    assert "run_analysis" in system and "Datasets and fields" in system
    assert client.post(url, json={"prompt": "orders"}, headers=h).status_code == 400
    assert client.post(url, json={"prompt": "orders"}, headers=h).get_json()["program"] == program
    assert client.post(url, json={"prompt": " "}, headers=h).status_code == 400
    assert client.post(url, json={"prompt": "orders"}, headers=h).status_code == 503
    assert widgets.extract_program("no program here") == ""
