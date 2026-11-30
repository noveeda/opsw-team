import json
import subprocess
import sys
from operator import add
from pathlib import Path
from types import ModuleType
from typing import Annotated, NotRequired, TypedDict

import pytest
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

ROOT = Path(__file__).resolve().parents[2]


class NoWriteState(TypedDict):
    status: str


class ParallelState(TypedDict):
    items: Annotated[list[str], add]
    summary: NotRequired[str]


def flight(state: ParallelState) -> dict:
    return {"items": ["flight"]}


def food(state: ParallelState) -> dict:
    return {"items": ["food"]}


def hotel(state: ParallelState) -> dict:
    return {"items": ["hotel"]}


def gather(state: ParallelState) -> dict:
    return {"summary": ", ".join(state["items"])}


def build_parallel_graph() -> StateGraph:
    graph = StateGraph(ParallelState)
    for function in (hotel, flight, food):
        graph.add_node(function)
        graph.add_edge(START, function.__name__)
    graph.add_node(gather)
    graph.add_edge(["hotel", "flight", "food"], "gather")
    graph.add_edge("gather", END)
    return graph


def route(state: ParallelState) -> dict:
    return {}


def build_routing_graph() -> StateGraph:
    graph = StateGraph(ParallelState)
    graph.add_node("router", route)
    graph.add_node(flight)
    graph.add_node(food)
    graph.add_edge(START, "router")
    graph.add_conditional_edges("router", lambda state: "항공", {"항공": "flight", "식사": "food"})
    graph.add_edge("flight", END)
    graph.add_edge("food", END)
    return graph


def scenario_module(scenario_id, build_graph, nodes, captions) -> ModuleType:
    scenario = ModuleType(scenario_id)
    scenario.__file__ = __file__
    scenario.ID = scenario_id
    scenario.TITLE = "테스트 시나리오"
    scenario.CONCEPT = "공유 State"
    scenario.INITIAL_STATE = {"items": ["initial"]}
    scenario.CAPTIONS = captions
    scenario.NODES = nodes
    scenario.build_graph = build_graph
    return scenario


def test_no_write_steps_are_preserved():
    from scenarios.export_trace import collect_steps

    def empty(state: NoWriteState) -> dict:
        return {}

    def no_update(state: NoWriteState) -> None:
        return None

    def finish(state: NoWriteState) -> dict:
        return {"status": "done"}

    builder = StateGraph(NoWriteState)
    for function in (empty, no_update, finish):
        builder.add_node(function)
    builder.add_edge(START, "empty")
    builder.add_edge("empty", "no_update")
    builder.add_edge("no_update", "finish")
    builder.add_edge("finish", END)
    graph = builder.compile(checkpointer=InMemorySaver())

    steps = collect_steps(graph, {"status": "initial"}, {"empty", "no_update", "finish"})

    assert [step["index"] for step in steps] == [0, 1, 2]
    assert [step["activeNodes"] for step in steps] == [["empty"], ["no_update"], ["finish"]]
    assert [step["updates"] for step in steps] == [
        {"empty": {}},
        {"no_update": {}},
        {"finish": {"status": "done"}},
    ]
    assert [step["state"] for step in steps] == [
        {"status": "initial"},
        {"status": "initial"},
        {"status": "done"},
    ]


def test_parallel_nodes_share_one_step():
    from scenarios.export_trace import collect_steps

    graph = build_parallel_graph().compile(checkpointer=InMemorySaver())
    steps = collect_steps(graph, {"items": ["initial"]}, {"flight", "food", "hotel", "gather"})

    assert [step["activeNodes"] for step in steps] == [["flight", "food", "hotel"], ["gather"]]
    assert steps[0]["updates"] == {
        "flight": {"items": ["flight"]},
        "food": {"items": ["food"]},
        "hotel": {"items": ["hotel"]},
    }
    assert steps[0]["state"] == {"items": ["initial", "flight", "food", "hotel"]}
    summary = "initial, flight, food, hotel"
    assert steps[1]["updates"] == {"gather": {"summary": summary}}
    assert steps[1]["state"] == {**steps[0]["state"], "summary": summary}


def test_trace_graph_and_source():
    from scenarios.export_trace import build_trace

    scenario = scenario_module(
        "s2",
        build_routing_graph,
        {"router": ("분류", route), "flight": ("항공", flight), "food": ("식사", food)},
        ["분류가 항공으로 보냅니다.", "항공 결과를 기록합니다."],
    )
    trace = build_trace(scenario)

    assert {node["id"]: node["label"] for node in trace["graph"]["nodes"]} == {
        START: "START", END: "END", "router": "분류", "flight": "항공", "food": "식사"
    }
    assert {
        (edge["source"], edge["target"], edge["conditional"], edge["label"])
        for edge in trace["graph"]["edges"]
    } == {
        (START, "router", False, None),
        ("router", "flight", True, "항공"),
        ("router", "food", True, "식사"),
        ("flight", END, False, None),
        ("food", END, False, None),
    }
    assert trace["source"] == Path(__file__).read_text(encoding="utf-8")
    assert trace["initialState"] == scenario.INITIAL_STATE
    assert [step["activeNodes"] for step in trace["steps"]] == [["router"], ["flight"]]
    assert [step["caption"] for step in trace["steps"]] == scenario.CAPTIONS

    source_lines = trace["source"].splitlines()
    assert trace["nodeCode"].keys() == scenario.NODES.keys()
    for node_id, (_, function) in scenario.NODES.items():
        span = trace["nodeCode"][node_id]
        assert source_lines[span["startLine"] - 1].startswith(f"def {function.__name__}(")
        assert source_lines[span["endLine"] - 1].lstrip().startswith("return ")


@pytest.mark.parametrize("captions", [[], ["첫째", "둘째", "셋째", "넷째"]])
def test_caption_count_must_equal_step_count(monkeypatch, captions):
    from scenarios import s1_blog
    from scenarios.export_trace import build_trace

    monkeypatch.setattr(s1_blog, "CAPTIONS", captions)

    with pytest.raises(ValueError, match="캡션"):
        build_trace(s1_blog)


def test_export_cli_writes_trace(tmp_path):
    from scenarios import s1_blog

    output_dir = tmp_path / "web" / "public" / "traces"
    result = subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "scenarios.export_trace", "scenarios.s1_blog",
         "--output-dir", str(output_dir)],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
    )
    assert result.returncode == 0, result.stderr
    path = output_dir / "s1.json"
    trace = json.loads(path.read_text(encoding="utf-8"))
    assert trace["id"] == "s1"
    assert trace["initialState"] == s1_blog.INITIAL_STATE
    assert [step["activeNodes"] for step in trace["steps"]] == [["researcher"], ["writer"], ["reviewer"]]

    validation = subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "trace_schema.validate", str(path)],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
    )
    assert validation.returncode == 0, validation.stdout + validation.stderr


def test_export_is_byte_deterministic(tmp_path):
    from scenarios import s1_blog
    from scenarios.export_trace import export_trace

    parallel = scenario_module(
        "s3",
        build_parallel_graph,
        {"flight": ("항공", flight), "food": ("식사", food), "hotel": ("숙소", hotel),
         "gather": ("취합", gather)},
        ["세 노드가 동시에 반환합니다.", "취합 노드가 결과를 읽습니다."],
    )
    for scenario in (s1_blog, parallel):
        path = export_trace(scenario, output_dir=tmp_path)
        first = path.read_bytes()
        assert export_trace(scenario, output_dir=tmp_path).read_bytes() == first
        assert b"\r" not in first and first.endswith(b"\n")
        assert scenario.TITLE in first.decode("utf-8")

    committed = ROOT / "web" / "public" / "traces" / "s1.json"
    assert committed.read_bytes() == (tmp_path / "s1.json").read_bytes()


def test_invalid_trace_keeps_existing_file(monkeypatch, tmp_path):
    from scenarios import s1_blog
    from scenarios.export_trace import export_trace

    path = export_trace(s1_blog, output_dir=tmp_path)
    original = path.read_bytes()
    monkeypatch.setattr(s1_blog, "CONCEPT", "")

    with pytest.raises(ValueError, match="concept"):
        export_trace(s1_blog, output_dir=tmp_path)

    assert path.read_bytes() == original
