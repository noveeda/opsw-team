import json
from pathlib import Path

import pytest
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langgraph.graph import END, START

from scenarios.export_trace import export_trace
from trace_schema.validate import validate_trace

PUBLIC_TRACE = Path(__file__).resolve().parents[2] / "web" / "public" / "traces" / "s2.json"


def test_support_graph_routes_once_and_ends():
    from scenarios import s2_support

    graph = s2_support.build_graph().compile()
    edges = graph.get_graph().edges

    assert {(edge.source, edge.target) for edge in edges if edge.conditional} == {
        ("classify", "refund"),
        ("classify", "technical_support"),
        ("classify", "general"),
    }
    assert {(edge.source, edge.target) for edge in edges if not edge.conditional} == {
        (START, "classify"),
        ("refund", END),
        ("technical_support", END),
        ("general", END),
    }

    updates = list(graph.stream(s2_support.INITIAL_STATE, stream_mode="updates"))
    assert [list(update) for update in updates] == [["classify"], ["refund"]]
    assert updates[0]["classify"] == {"category": "환불"}
    assert "환불" in updates[1]["refund"]["response"]


@pytest.mark.parametrize(
    ("category", "target"),
    [("환불", "refund"), ("기술지원", "technical_support"), ("일반", "general")],
)
def test_support_routes_by_category_written_by_fake_model(monkeypatch, category, target):
    from scenarios import s2_support

    model = FakeListChatModel(responses=[category])

    def invoke(self, prompt, *args, **kwargs):
        assert s2_support.INITIAL_STATE["inquiry"] in prompt
        return original_invoke(model, prompt, *args, **kwargs)

    original_invoke = FakeListChatModel.invoke
    monkeypatch.setattr(FakeListChatModel, "invoke", invoke)
    graph = s2_support.build_graph().compile()
    updates = list(graph.stream(s2_support.INITIAL_STATE, stream_mode="updates"))

    assert updates[0] == {"classify": {"category": category}}
    assert [list(update) for update in updates] == [["classify"], [target]]


def test_support_trace_matches_demo_and_is_byte_deterministic(tmp_path):
    from scenarios import s2_support

    first = export_trace(s2_support, tmp_path / "first").read_bytes()
    second = export_trace(s2_support, tmp_path / "second").read_bytes()
    assert first == second == PUBLIC_TRACE.read_bytes()
    assert b"\r" not in first and first.endswith(b"\n")

    trace = json.loads(first.decode("utf-8"))
    assert validate_trace(trace) == []
    assert trace["initialState"] == s2_support.INITIAL_STATE
    assert {
        (edge["target"], edge["label"])
        for edge in trace["graph"]["edges"]
        if edge["conditional"]
    } == {("refund", "환불"), ("technical_support", "기술지원"), ("general", "일반")}

    classify, refund = trace["steps"]
    assert classify["activeNodes"] == ["classify"]
    assert classify["state"]["category"] == "환불"
    assert "중복 결제" in classify["caption"]
    assert "환불 노드" in classify["caption"]
    assert refund["activeNodes"] == ["refund"]
    assert refund["state"]["response"] == refund["updates"]["refund"]["response"]
