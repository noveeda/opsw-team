import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest

from trace_schema.validate import load_trace, validate_trace

ROOT = Path(__file__).resolve().parents[2]
SAMPLE = Path(__file__).resolve().parents[1] / "examples" / "s1.sample.json"


@pytest.fixture
def trace():
    return copy.deepcopy(load_trace(SAMPLE))


def test_sample_is_valid(trace):
    assert validate_trace(trace) == []


def test_load_trace_reads_korean_utf8(tmp_path):
    p = tmp_path / "t.json"
    p.write_bytes(json.dumps({"title": "블로그 글 작성"}, ensure_ascii=False).encode("utf-8"))
    assert load_trace(p)["title"] == "블로그 글 작성"


def test_missing_caption_is_error(trace):
    del trace["steps"][0]["caption"]
    assert validate_trace(trace)


def test_unknown_top_level_field_is_error(trace):
    trace["extra"] = 1
    assert validate_trace(trace)


def test_edge_to_unknown_node_is_error(trace):
    trace["graph"]["edges"][0]["target"] = "ghost"
    errors = validate_trace(trace)
    assert any("ghost" in e for e in errors)


def test_update_from_inactive_node_is_error(trace):
    trace["steps"][0]["updates"]["reviewer"] = {}
    errors = validate_trace(trace)
    assert any("reviewer" in e for e in errors)


def test_parallel_step_is_valid(trace):
    # researcher와 reviewer는 엣지로 직접 이어지지 않으므로 같은 슈퍼스텝에 있을 수 있다
    step = trace["steps"][0]
    step["activeNodes"] = ["researcher", "reviewer"]
    step["updates"]["reviewer"] = {"review": "좋음"}
    assert validate_trace(trace) == []


def test_edge_connected_nodes_in_same_step_is_error(trace):
    # writer→reviewer 엣지가 있으므로 같은 슈퍼스텝에서 실행될 수 없다 (슈퍼스텝을 잘못 묶은 추출기 버그)
    step = trace["steps"][1]
    step["activeNodes"] = ["writer", "reviewer"]
    step["updates"]["reviewer"] = {"review": "좋음"}
    errors = validate_trace(trace)
    assert any("writer" in e and "reviewer" in e for e in errors)


def test_empty_update_is_valid(trace):
    trace["steps"][2]["updates"] = {"reviewer": {}}
    assert validate_trace(trace) == []


def test_node_code_beyond_source_is_error(trace):
    line_count = len(trace["source"].splitlines())
    trace["nodeCode"]["writer"]["endLine"] = line_count + 1
    assert validate_trace(trace)


def test_non_sequential_index_is_error(trace):
    trace["steps"][1]["index"] = 5
    assert validate_trace(trace)


def test_missing_node_code_for_agent_is_error(trace):
    del trace["nodeCode"]["writer"]
    errors = validate_trace(trace)
    assert any("writer" in e for e in errors)


def test_cli_exit_codes(tmp_path, trace):
    ok = subprocess.run([sys.executable, "-m", "trace_schema.validate", str(SAMPLE)])
    assert ok.returncode == 0

    del trace["steps"][0]["caption"]
    bad_file = tmp_path / "bad.json"
    bad_file.write_text(json.dumps(trace, ensure_ascii=False), encoding="utf-8")
    bad = subprocess.run([sys.executable, "-m", "trace_schema.validate", str(bad_file)])
    assert bad.returncode == 1


def test_cli_expands_wildcards_itself():
    # PowerShell은 네이티브 프로그램에 *.json을 펼쳐 주지 않으므로 검증기가 직접 펼친다
    result = subprocess.run(
        [sys.executable, "-m", "trace_schema.validate", "trace_schema/examples/*.json"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_cli_reports_missing_file_without_traceback():
    result = subprocess.run(
        [sys.executable, "-m", "trace_schema.validate", "web/public/traces/nothing-*.json"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
    )
    assert result.returncode == 1
    assert "Traceback" not in result.stderr
    assert "nothing-*.json" in result.stdout
