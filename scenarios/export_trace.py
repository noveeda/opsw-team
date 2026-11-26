"""LangGraph 실행을 웹의 trace 형식으로 변환한다."""

import argparse
import json
from collections.abc import Collection, Sequence
from copy import deepcopy
from importlib import import_module
from inspect import getfile, getsourcelines
from pathlib import Path
from tempfile import NamedTemporaryFile
from types import ModuleType
from typing import Any

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START
from langgraph.graph.state import CompiledStateGraph

from trace_schema.validate import validate_trace

TRACE_DIR = Path(__file__).resolve().parents[1] / "web" / "public" / "traces"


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


def build_trace(scenario: ModuleType) -> dict[str, Any]:
    graph = scenario.build_graph().compile(checkpointer=InMemorySaver())
    initial_state = deepcopy(scenario.INITIAL_STATE)
    steps = collect_steps(graph, deepcopy(initial_state), scenario.NODES)
    captions = scenario.CAPTIONS
    if len(captions) != len(steps):
        raise ValueError(f"{scenario.ID}: 캡션 {len(captions)}개와 실행 단계 {len(steps)}개가 일치해야 합니다.")
    for step, caption in zip(steps, captions):
        step["caption"] = caption

    source_path = Path(getfile(scenario)).resolve()
    node_labels = {START: "START", END: "END"}
    node_code = {}
    for node_id, (label, function) in scenario.NODES.items():
        if Path(getfile(function)).resolve() != source_path:
            raise ValueError(f"{node_id}: 노드 함수는 시나리오 파일에 정의되어야 합니다.")
        lines, start_line = getsourcelines(function)
        node_labels[node_id] = label
        node_code[node_id] = {"startLine": start_line, "endLine": start_line + len(lines) - 1}

    diagram = graph.get_graph()
    edges = sorted(
        diagram.edges,
        key=lambda edge: (edge.source, edge.target, edge.conditional, edge.data or ""),
    )
    return {
        "id": scenario.ID,
        "title": scenario.TITLE,
        "concept": scenario.CONCEPT,
        "graph": {
            "nodes": [{"id": node_id, "label": node_labels[node_id]} for node_id in sorted(diagram.nodes)],
            "edges": [
                {"source": edge.source, "target": edge.target, "conditional": edge.conditional, "label": edge.data}
                for edge in edges
            ],
        },
        "source": source_path.read_text(encoding="utf-8"),
        "nodeCode": node_code,
        "initialState": initial_state,
        "steps": steps,
    }


def export_trace(scenario: ModuleType, output_dir: Path = TRACE_DIR) -> Path:
    trace = build_trace(scenario)
    errors = validate_trace(trace)
    if errors:
        raise ValueError(f"{scenario.ID}: trace 검증에 실패했습니다.\n" + "\n".join(errors))

    content = json.dumps(trace, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n"
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"{trace['id']}.json"
    stream = NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="\n", dir=output_dir, suffix=".tmp", delete=False,
    )
    temporary_path = Path(stream.name)
    try:
        with stream:
            stream.write(content)
        temporary_path.replace(path)
    finally:
        temporary_path.unlink(missing_ok=True)
    return path


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="LangGraph 시나리오를 trace JSON으로 저장합니다.")
    parser.add_argument("scenario", help="시나리오 모듈 이름 (예: scenarios.s1_blog)")
    parser.add_argument("--output-dir", type=Path, default=TRACE_DIR, help="trace 저장 폴더")
    args = parser.parse_args(argv)

    try:
        export_trace(import_module(args.scenario), output_dir=args.output_dir)
    except (ImportError, OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
