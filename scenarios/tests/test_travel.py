import json
import subprocess
import sys
from pathlib import Path

from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langgraph.graph import END, START

from trace_schema.validate import validate_trace

ROOT = Path(__file__).resolve().parents[2]
PUBLIC_TRACE = ROOT / "web" / "public" / "traces" / "s3.json"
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


def test_travel_trace_shows_reducer():
    trace = json.loads(PUBLIC_TRACE.read_text(encoding="utf-8"))
    assert trace["id"] == "s3"
    assert trace["initialState"]["recommendations"] == []
    assert {(edge["source"], edge["target"]) for edge in trace["graph"]["edges"]} == {
        (START, "flight"),
        (START, "food"),
        (START, "hotel"),
        ("flight", "gather"),
        ("food", "gather"),
        ("hotel", "gather"),
        ("gather", END),
    }

    parallel, gather = trace["steps"]
    assert parallel["activeNodes"] == PARALLEL_NODES
    assert gather["activeNodes"] == ["gather"]

    updates = parallel["updates"]
    assert sorted(updates) == PARALLEL_NODES
    assert all(len(update["recommendations"]) == 1 for update in updates.values())
    combined = [updates[node_id]["recommendations"][0] for node_id in PARALLEL_NODES]
    assert parallel["state"] == {**trace["initialState"], "recommendations": combined}
    assert "각자 추천을 한 건씩 반환" in parallel["caption"]
    assert "리듀서(reducer)가 세 반환값을" in parallel["caption"]
    assert "합쳐진 추천 목록을 읽어" in gather["caption"]

    itinerary = gather["updates"]["gather"]["itinerary"]
    assert all(item in itinerary for item in combined)
    assert gather["state"] == {**parallel["state"], "itinerary": itinerary}


def test_travel_export_is_byte_deterministic(tmp_path):
    first = PUBLIC_TRACE.read_bytes()
    assert b"\r" not in first and first.endswith(b"\n")
    assert validate_trace(json.loads(first.decode("utf-8"))) == []

    for run_name in ("first", "second"):
        output_dir = tmp_path / run_name
        result = subprocess.run(
            [sys.executable, "-X", "utf8", "-m", "scenarios.export_trace", "scenarios.s3_travel",
             "--output-dir", str(output_dir)],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
        )
        assert result.returncode == 0, result.stdout + result.stderr
        assert (output_dir / "s3.json").read_bytes() == first
