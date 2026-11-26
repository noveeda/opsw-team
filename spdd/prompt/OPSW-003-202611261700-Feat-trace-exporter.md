# OPSW-003 trace 추출기 + 시나리오 1 — REASONS Canvas

- ID: OPSW-003
- 요구사항: `requirements/OPSW-003-trace-exporter.md`
- 분석: `spdd/analysis/OPSW-003-202611261656-Analysis-trace-exporter.md`
- 작성일: 2026-11-26
- 담당: @leesoochan85 (Codex)

> 이 Canvas는 손으로 직접 고치지 않는다. 바꿀 때는 `spdd-prompt-update`(요구사항 변경) 또는 `spdd-sync`(코드 쪽 변경)를 쓴다.

## R — Requirements

웹에서 재생할 trace를 실제 LangGraph 실행에서 만들고, 블로그 시나리오로 공유 State의 부분 갱신을 보여준다.

| ID | 인수 조건 | 확인 방법 |
|---|---|---|
| R1 | `scenarios/export_trace.py`가 시나리오 모듈을 받아 trace JSON을 `web/public/traces/<id>.json`으로 쓴다 | O4 `test_export_cli_writes_trace`에서 모듈 경로로 CLI를 실행하고 파일 경로와 `id`를 확인한다. |
| R2 | `scenarios/s1_blog.py`: 리서처 → 작가 → 검토자 순차 그래프 (블로그 글 작성) | O1 `test_blog_graph_runs_in_order`에서 노드 순서와 이전 노드가 남긴 필드를 확인한다. |
| R3 | LLM 자리에는 langchain-core의 가짜 채팅 모델만 쓴다. 실제 LLM 호출·API 키 없음 | O1 `test_blog_uses_fake_model`에서 가짜 모델의 `invoke`에 전달된 입력과 그 모델의 응답이 상태에 반영됐는지 확인한다. |
| R4 | 타임라인 한 칸 = LangGraph 슈퍼스텝 하나. 병렬 노드는 같은 단계의 `activeNodes`에 함께 들어간다 | O2 `test_parallel_nodes_share_one_step`에서 세 병렬 노드가 같은 단계에 있고 취합 노드는 다음 단계에 있는지 확인한다. |
| R5 | 슈퍼스텝 구분은 체크포인트 기록(`get_state_history`, 입력 스냅샷인 step -1은 제외) 또는 `tasks`/`debug` 스트림으로 한다. `values` 청크 경계로 묶지 않는다 (아무것도 쓰지 않은 슈퍼스텝은 `values`가 나오지 않아 두 단계가 하나로 합쳐진다. 검증기가 엣지로 이어진 두 노드가 한 단계에 있으면 오류를 낸다) | O2 `test_no_write_steps_are_preserved`에서 상태 변경이 없는 인접 노드 두 개가 순서대로 각기 다른 단계에 있는지 확인한다. |
| R6 | 노드가 `{}` 또는 `None`을 반환하면 LangGraph `updates` 스트림은 `None`을 준다. trace에는 `{}`로 정규화해 쓴다 (스키마는 `null`을 허용하지 않음) | O2 `test_no_write_steps_are_preserved`에서 두 노드가 모두 기록되며 `updates`의 값이 각각 `{}`인지 확인한다. |
| R7 | `updates`는 노드별 반환값, `state`는 reducer 적용 후 전체 state, `initialState`는 그래프 입력값 | O2 `test_parallel_nodes_share_one_step`과 O4 `test_export_cli_writes_trace`에서 병합 전 반환값, 병합 후 상태, 최초 입력을 비교한다. |
| R8 | 그래프 구조(`graph.nodes`, `graph.edges`)는 컴파일된 그래프에서 추출한다 (손으로 쓰지 않음). START/END id는 `__start__`/`__end__` | O3 `test_trace_graph_and_source`에서 실제 그래프의 노드와 엣지, START/END, 조건부 엣지의 라벨을 확인한다. |
| R9 | `source`는 시나리오 .py 전체, `nodeCode`는 각 노드 함수의 줄 범위 | O3 `test_trace_graph_and_source`에서 파일 전체 내용 및 1부터 세는 줄 범위에 각 함수 선언이 들어가는지 확인한다. |
| R10 | 캡션은 시나리오 .py 안에 단계별 문장 목록으로 두고, 개수가 실제 단계 수와 다르면 실패한다 | O3 `test_caption_count_must_equal_step_count`에서 캡션이 하나 적거나 많은 경우를 검증한다. |
| R11 | 출력이 `uv run python -m trace_schema.validate`를 통과한다 | O4 `test_export_cli_writes_trace`에서 생성 파일을 검증 CLI에 전달해 종료 코드가 0인지 확인한다. |
| R12 | 같은 시나리오를 두 번 추출한 결과가 바이트 단위로 같다 (Windows에서도: `encoding="utf-8"`, `newline="\n"`) | O4 `test_export_is_byte_deterministic`에서 블로그와 병렬 테스트 그래프를 두 번 내보내 각각 바이트가 같은지, UTF-8과 LF로 읽히는지 확인한다. |
| R13 | 위 항목들이 pytest로 검증된다 (`scenarios/tests/`, `pyproject.toml`의 `testpaths`에 추가) | O4 `uv run pytest`가 `scenarios/tests/`를 자동 수집하고 전체 테스트를 통과한다. |

## E — Entities

| 엔티티 | 필드와 관계 |
|---|---|
| 시나리오 모듈 | `ID`, `TITLE`, `CONCEPT`, `INITIAL_STATE`, `CAPTIONS`, `NODES`를 정의한다. `NODES`는 노드 ID에서 `(표시 이름, 함수)`로의 매핑이다. `build_graph()`는 컴파일 전 `StateGraph`를 반환한다. |
| Trace | `id`, `title`, `concept`, `graph`, `source`, `nodeCode`, `initialState`, `steps`를 담는다. |
| Graph | `nodes`의 항목은 `id`, `label`을 가진다. `edges`의 항목은 `source`, `target`, `conditional`, `label`을 가진다. |
| Node code span | `nodeCode`는 노드 ID를 `startLine`, `endLine`에 연결한다. 줄 번호는 1부터 세고 양끝을 포함한다. |
| Step | `index`, `activeNodes`, `caption`, `updates`, `state`를 담는다. `index`는 0부터 세며 `updates`의 키는 해당 단계의 노드 ID다. |
| 블로그 State | `topic`을 입력으로 받고, 리서처는 `notes`, 작가는 `draft`, 검토자는 `feedback`을 각각 반환한다. |

## A — Approach

시나리오를 새 `InMemorySaver`로 컴파일하고 `debug`·`updates` 스트림을 함께 읽는다. `debug`의 작업과 체크포인트에서 슈퍼스텝 경계와 완료 후 상태를 얻고, 각 슈퍼스텝에 해당하는 `updates`에서 노드별 반환값을 가져온다. `initialState`는 그래프에 전달한 입력으로 채운다. `get_state_history()`로 사후 스냅샷을 읽는 대안은 노드별 반환을 별도로 수집하고 연결해야 한다. [LangGraph 스트리밍 문서](https://docs.langchain.com/oss/python/langgraph/streaming#debug)

`get_graph()`에서 연결 구조를 얻고, 표시 이름과 함수 위치는 시나리오 모듈의 `NODES`와 소스 파일을 사용한다. `validate_trace`로 검사한 뒤 JSON을 저장한다.

## S — Structure

| 경로 | 역할 |
|---|---|
| `scenarios/__init__.py` | 시나리오 Python 패키지. |
| `scenarios/s1_blog.py` | 블로그 그래프, 가짜 모델 응답, 입력값, 노드 정보, 단계별 캡션. |
| `scenarios/export_trace.py` | 그래프 실행과 추출, 기존 `trace_schema.validate.validate_trace` 호출, JSON 저장, 모듈 이름을 받는 CLI. |
| `scenarios/tests/test_blog.py` | 블로그 그래프의 실행 순서와 가짜 모델 검증. |
| `scenarios/tests/test_export_trace.py` | 빈 갱신, 병렬 실행과 reducer, 메타데이터, 캡션 길이, CLI와 파일 결정성 검증. |
| `pyproject.toml`, `uv.lock` | Python 의존성과 pytest 탐색 경로 갱신. |
| `web/public/traces/s1.json` | CLI로 생성한 시나리오 1 실행 기록. |

- `langgraph>=1.2.24,<1.3`은 그래프 실행과 메모리 체크포인터, 작업 및 상태 이벤트를 제공한다. [LangGraph 1.2.24](https://pypi.org/project/langgraph/1.2.24/)
- `langchain-core>=1.8.5,<2`는 고정 응답을 반환하는 `FakeListChatModel`을 제공한다. 정확한 설치 버전은 `uv.lock`에 기록한다. [LangChain Core 1.8.5](https://pypi.org/project/langchain-core/1.8.5/) · [가짜 모델 API](https://reference.langchain.com/python/langchain-core/language_models/fake_chat_models/FakeListChatModel)

## O — Operations

1. **블로그 시나리오와 Python 환경** — 프로젝트 의존성과 pytest 탐색 경로를 설정한다. `topic`으로 시작해 리서처, 작가, 검토자가 고정 응답에서 각자 한 필드를 추가하는 `StateGraph`를 만든다. 각 노드의 프롬프트에는 그 노드가 읽은 State 값을 넣는다. 완료 확인은 `test_blog_graph_runs_in_order`, `test_blog_uses_fake_model`이다.
2. **슈퍼스텝 추출** — 스트림에서 실제 작업 노드와 해당 슈퍼스텝 완료 후 스냅샷을 연결해 단계 데이터를 만든다. 입력 처리와 내부 작업은 타임라인에서 제외한다. 결과가 없는 실제 작업은 단계와 빈 `updates` 항목을 갖는다. 병렬 실행의 활성 노드는 노드 ID 순으로 기록하고 LangGraph가 병합한 상태 값의 순서는 보존한다. 완료 확인은 `test_no_write_steps_are_preserved`, `test_parallel_nodes_share_one_step`이다.
3. **그래프·소스·캡션 기록** — 컴파일된 그래프에서 구조를 얻고, 조건부 라벨은 그래프에 있는 값을 사용한다. UTF-8로 시나리오 소스를 읽어 노드 함수 줄 범위를 채우고, 단계 수와 캡션 수가 같은지 확인한다. 완료 확인은 `test_trace_graph_and_source`, `test_caption_count_must_equal_step_count`다.
4. **검증 후 trace 저장** — `uv run python -m scenarios.export_trace scenarios.s1_blog`로 시나리오 1 trace를 만들고 `web/public/traces/s1.json`에 커밋한다. 테스트에서는 임시 출력 경로를 사용할 수 있게 한다. 완료 확인은 `test_export_cli_writes_trace`, `test_export_is_byte_deterministic`, `uv run pytest`, `uv run python -m trace_schema.validate web/public/traces/*.json`이다. 웹에서 사용하는 `s1.json`이 교체되므로 `npm --prefix web test`와 `npm --prefix web run build`도 확인한다.

## N — Norms

`AGENTS.md`의 코딩 규칙(5절)을 따른다. 이 기능에만 추가로 적용할 규칙은 다음과 같다.

- 노드 ID는 영어로, 노드의 표시 이름과 캡션은 한국어로 작성한다. START/END는 기존 표기를 사용한다.
- 병렬 노드 ID와 직렬화의 객체 키 순서는 일정하게 처리한다. JSON은 `encoding="utf-8"`, `newline="\n"`, `ensure_ascii=False`를 사용한다.

## S — Safeguards

`AGENTS.md`의 절대 규칙(2절)을 따른다. 이 기능의 제약은 다음과 같다.

- 모델 실행에는 `langchain-core`의 가짜 채팅 모델만 사용한다. 고정된 입력과 응답으로 실행한다.
- 기존 `trace_schema/trace.schema.json`을 계약으로 삼는다. JSON에는 그래프가 생성한 실행 ID와 타임스탬프를 포함하지 않는다.
- 캡션 수가 맞지 않거나 trace 검증 오류가 있으면 저장 전에 실패한다. 상태를 쓰지 않은 실제 노드도 정상적인 실행 단계로 표시한다.

## 변경 이력

- 2026-11-26 최초 작성
