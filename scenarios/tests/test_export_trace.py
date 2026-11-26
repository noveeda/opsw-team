from operator import add
from typing import Annotated, NotRequired, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph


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
