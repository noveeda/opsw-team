import json
from pathlib import Path

from langgraph.graph import END, START

from scenarios.export_trace import export_trace
from trace_schema.validate import validate_trace

PUBLIC_TRACE = Path(__file__).resolve().parents[2] / "web" / "public" / "traces" / "s4.json"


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


def test_writer_changes_draft_when_only_feedback_changes():
    from scenarios import s4_code_review

    state = s4_code_review.INITIAL_STATE | s4_code_review.writer(s4_code_review.INITIAL_STATE)
    strip = s4_code_review.writer({**state, "feedback": "앞뒤 공백을 제거하세요."})
    lower = s4_code_review.writer({**state, "feedback": "소문자로 변환하세요."})

    assert strip["iteration"] == lower["iteration"] == 2
    assert strip["draft"] == "def normalize(text):\n    return text.strip()\n"
    assert lower["draft"] == "def normalize(text):\n    return text.lower()\n"


def test_code_review_trace_is_deterministic(tmp_path):
    from scenarios import s4_code_review

    first = export_trace(s4_code_review, tmp_path / "first").read_bytes()
    second = export_trace(s4_code_review, tmp_path / "second").read_bytes()
    assert first == second == PUBLIC_TRACE.read_bytes()
    assert b"\r" not in first and first.endswith(b"\n")

    trace = json.loads(first.decode("utf-8"))
    assert validate_trace(trace) == []
    assert trace["initialState"]["iteration"] == 0
    steps = trace["steps"]
    assert [step["activeNodes"] for step in steps] == [["writer"], ["reviewer"]] * 3
    assert [step["state"]["iteration"] for step in steps] == [1, 1, 2, 2, 3, 3]
    assert "수정 필요" in steps[1]["caption"]
    assert steps[-1]["state"]["verdict"] == "통과"
    assert "통과" in steps[-1]["caption"]
    assert {
        edge["label"] for edge in trace["graph"]["edges"] if edge["conditional"]
    } == {"수정 필요", "통과"}

    source_lines = trace["source"].splitlines()
    for step in steps:
        node = step["activeNodes"][0]
        span = trace["nodeCode"][node]
        lines = source_lines[span["startLine"] - 1 : span["endLine"]]
        assert lines[0].startswith(f"def {node}(")
        assert "return " in lines[-1]
