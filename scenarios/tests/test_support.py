import pytest
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langgraph.graph import END, START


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
