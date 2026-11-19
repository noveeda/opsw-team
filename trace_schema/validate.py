"""trace JSON 검증기.

사용법: uv run python -m trace_schema.validate <파일 또는 패턴> [...]
패턴(*.json)은 검증기가 직접 펼친다 (PowerShell은 펼쳐 주지 않음).
"""

import glob
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

SCHEMA_PATH = Path(__file__).with_name("trace.schema.json")
START, END = "__start__", "__end__"

_validator = Draft202012Validator(json.loads(SCHEMA_PATH.read_text(encoding="utf-8")))


def load_trace(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def validate_trace(trace: dict) -> list[str]:
    """오류 메시지 목록을 돌려준다. 빈 목록이면 유효하다."""
    errors = [
        f"{'/'.join(map(str, e.absolute_path)) or '(root)'}: {e.message}"
        for e in _validator.iter_errors(trace)
    ]
    if errors:
        return errors
    return _cross_reference_errors(trace)


def _cross_reference_errors(trace: dict) -> list[str]:
    errors = []
    node_ids = {n["id"] for n in trace["graph"]["nodes"]}

    for i, edge in enumerate(trace["graph"]["edges"]):
        for end in ("source", "target"):
            if edge[end] not in node_ids:
                errors.append(f"graph/edges/{i}/{end}: 알 수 없는 노드 '{edge[end]}'")

    line_count = len(trace["source"].splitlines())
    for node_id, span in trace["nodeCode"].items():
        if node_id not in node_ids:
            errors.append(f"nodeCode: 알 수 없는 노드 '{node_id}'")
        if span["startLine"] > span["endLine"]:
            errors.append(f"nodeCode/{node_id}: startLine이 endLine보다 큼")
        if span["endLine"] > line_count:
            errors.append(f"nodeCode/{node_id}: endLine {span['endLine']}이 source 줄 수 {line_count}를 넘음")

    for node_id in sorted(node_ids - {START, END} - trace["nodeCode"].keys()):
        errors.append(f"nodeCode: 노드 '{node_id}'의 코드 위치가 없음")

    edges = {(e["source"], e["target"]) for e in trace["graph"]["edges"]}

    for i, step in enumerate(trace["steps"]):
        active = set(step["activeNodes"])
        for source, target in sorted(edges):
            if source in active and target in active:
                errors.append(
                    f"steps/{i}/activeNodes: 엣지로 이어진 '{source}'와 '{target}'는 같은 슈퍼스텝에 있을 수 없음"
                )
        if step["index"] != i:
            errors.append(f"steps/{i}/index: {i}이어야 하는데 {step['index']}")
        for node_id in step["activeNodes"]:
            if node_id not in node_ids:
                errors.append(f"steps/{i}/activeNodes: 알 수 없는 노드 '{node_id}'")
        for node_id in step["updates"]:
            if node_id not in step["activeNodes"]:
                errors.append(f"steps/{i}/updates: 이 단계에서 실행되지 않은 노드 '{node_id}'")

    return errors


def main(argv: list[str]) -> int:
    failed = False
    for pattern in argv:
        paths = sorted(glob.glob(pattern)) if any(c in pattern for c in "*?[") else [pattern]
        if not paths or not Path(paths[0]).is_file():
            print(f"{pattern}: 파일을 찾을 수 없음")
            failed = True
            continue
        failed = _check_files(paths) or failed
    return 1 if failed else 0


def _check_files(paths: list[str]) -> bool:
    failed = False
    for path in paths:
        try:
            errors = validate_trace(load_trace(path))
        except (OSError, json.JSONDecodeError) as e:
            errors = [f"읽을 수 없음: {e}"]
        for error in errors:
            print(f"{path}: {error}")
        failed = failed or bool(errors)
    return failed


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
