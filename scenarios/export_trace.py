"""LangGraph 실행을 웹의 trace 형식으로 변환한다."""

from collections.abc import Collection
from copy import deepcopy
from typing import Any

from langgraph.graph.state import CompiledStateGraph


def collect_steps(
    graph: CompiledStateGraph,
    initial_state: dict[str, Any],
    node_ids: Collection[str],
) -> list[dict[str, Any]]:
    steps = []
    pending_updates: dict[str, dict[str, Any]] = {}
    config = {"configurable": {"thread_id": "trace"}}

    for chunk in graph.stream(initial_state, config, stream_mode=["debug", "updates"], version="v2"):
        if chunk["type"] == "updates":
            for node_id, update in chunk["data"].items():
                if node_id in pending_updates:
                    pending_updates[node_id] = deepcopy(update) if update is not None else {}
            continue

        event = chunk["data"]
        if event["type"] == "task":
            node_id = event["payload"]["name"]
            if node_id in node_ids:
                pending_updates[node_id] = {}
        elif event["type"] == "checkpoint" and pending_updates:
            # The checkpoint arrives after LangGraph applies the step's writes.
            active_nodes = sorted(pending_updates)
            steps.append(
                {
                    "index": len(steps),
                    "activeNodes": active_nodes,
                    "updates": {node_id: pending_updates[node_id] for node_id in active_nodes},
                    "state": deepcopy(event["payload"]["values"]),
                }
            )
            pending_updates.clear()

    return steps
