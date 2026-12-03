from langgraph.graph import END, START


def test_code_review_rotates_and_ends():
    from scenarios import s4_code_review

    graph = s4_code_review.build_graph().compile()
    edges = graph.get_graph().edges
    assert {(edge.source, edge.target) for edge in edges if not edge.conditional} == {
        (START, "writer"),
        ("writer", "reviewer"),
    }
    assert {
        (edge.source, edge.target, edge.data) for edge in edges if edge.conditional
    } == {
        ("reviewer", "writer", "수정 필요"),
        ("reviewer", END, "통과"),
    }

    steps = list(graph.stream(s4_code_review.INITIAL_STATE, stream_mode="values"))
    assert [step["iteration"] for step in steps] == [0, 1, 1, 2, 2, 3, 3]
    assert [steps[index]["verdict"] for index in (2, 4, 6)] == [
        "수정 필요",
        "수정 필요",
        "통과",
    ]
    assert "\n    return text\n" in steps[1]["draft"]
    assert "text.strip()" in steps[3]["draft"]
    assert "text.strip().lower()" in steps[5]["draft"]
