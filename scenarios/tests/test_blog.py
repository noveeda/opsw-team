def test_blog_graph_runs_in_order():
    from scenarios import s1_blog

    graph = s1_blog.build_graph().compile()
    updates = list(graph.stream(s1_blog.INITIAL_STATE, stream_mode="updates"))

    assert [list(update) for update in updates] == [["researcher"], ["writer"], ["reviewer"]]
    notes = updates[0]["researcher"]["notes"]
    draft = updates[1]["writer"]["draft"]
    feedback = updates[2]["reviewer"]["feedback"]
    assert notes and draft and feedback
    assert graph.invoke(s1_blog.INITIAL_STATE) == {
        **s1_blog.INITIAL_STATE,
        "notes": notes,
        "draft": draft,
        "feedback": feedback,
    }


def test_blog_uses_fake_model(monkeypatch):
    from scenarios import s1_blog

    from langchain_core.language_models.fake_chat_models import FakeListChatModel

    calls = []
    real_invoke = FakeListChatModel.invoke

    def record_invoke(self, prompt, *args, **kwargs):
        response = real_invoke(self, prompt, *args, **kwargs)
        calls.append((prompt, response.content))
        return response

    monkeypatch.setattr(FakeListChatModel, "invoke", record_invoke)
    state = s1_blog.build_graph().compile().invoke(s1_blog.INITIAL_STATE)

    assert len(calls) == 3
    assert state["topic"] in calls[0][0]
    assert state["notes"] == calls[0][1].splitlines()
    assert all(note in calls[1][0] for note in state["notes"])
    assert state["draft"] == calls[1][1]
    assert state["draft"] in calls[2][0]
    assert state["feedback"] == calls[2][1]
