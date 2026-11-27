from langchain_core.language_models.fake_chat_models import FakeListChatModel

PARALLEL_NODES = ["flight", "food", "hotel"]


def test_travel_graph_combines_parallel_recommendations():
    from scenarios import s3_travel

    graph = s3_travel.build_graph().compile()
    updates = list(graph.stream(s3_travel.INITIAL_STATE, stream_mode="updates"))
    assert len(updates) == 4
    assert list(updates[-1]) == ["gather"]

    recommendations = {
        node_id: delta["recommendations"]
        for update in updates[:-1]
        for node_id, delta in update.items()
    }
    assert sorted(recommendations) == PARALLEL_NODES
    assert all(len(items) == 1 for items in recommendations.values())

    combined = [recommendations[node_id][0] for node_id in PARALLEL_NODES]
    assert len(set(combined)) == 3
    itinerary = updates[-1]["gather"]["itinerary"]
    assert all(item in itinerary for item in combined)
    assert graph.invoke(s3_travel.INITIAL_STATE) == {
        **s3_travel.INITIAL_STATE,
        "recommendations": combined,
        "itinerary": itinerary,
    }


def test_travel_agents_use_fake_models(monkeypatch):
    from scenarios import s3_travel

    calls = []
    original_invoke = FakeListChatModel.invoke

    def record_invoke(self, prompt, *args, **kwargs):
        response = original_invoke(self, prompt, *args, **kwargs)
        calls.append((self, prompt, response.content))
        return response

    monkeypatch.setattr(FakeListChatModel, "invoke", record_invoke)
    final_state = s3_travel.build_graph().compile().invoke(s3_travel.INITIAL_STATE)

    assert len(calls) == 3
    assert len({id(model) for model, _, _ in calls}) == 3
    assert all(final_state["destination"] in prompt for _, prompt, _ in calls)
    assert sorted(content for _, _, content in calls) == sorted(final_state["recommendations"])
