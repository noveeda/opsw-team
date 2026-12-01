# OPSW-006 고객 문의 처리 — REASONS Canvas

- ID: OPSW-006
- 요구사항: `requirements/OPSW-006-scenario-2-routing.md`
- 분석: `spdd/analysis/OPSW-006-202612011449-Analysis-scenario-2-routing.md`
- 작성일: 2026-12-01
- 담당: Joo0201 (Codex)

> 변경은 `spdd-prompt-update` 또는 `spdd-sync`를 사용한다.

## R — Requirements

| 인수 조건 | 확인 방법 |
|---|---|
| `scenarios/s2_support.py`에서 분류 → 환불 / 기술지원 / 일반 중 하나 → 종료를 구현한다. | 컴파일한 그래프의 세 분기와 각 종료 엣지를 검사한다. |
| 한 번만 라우팅하며 분류 노드로 복귀하는 루프가 없다. | 그래프 엣지와 두 실행 단계의 순서를 검증한다. |
| 분류 결과를 State의 `category`에 기록하고 `add_conditional_edges`에서 그 값으로 분기한다. | 분류 업데이트와 세 값에 대한 라우터 반환을 검사한다. |
| 조건부 엣지 3개에 분기 조건 라벨이 있다. | 추출 trace의 조건부 엣지와 라벨을 확인한다. |
| 한 번의 실행에서 한 경로만 보여준다. | `activeNodes`가 분류와 환불 순서인지 확인한다. |
| 캡션이 무엇을 보고 어디로 보냈는지 설명한다. | 분류 캡션에 판단 근거인 중복 결제와 대상인 환불이 포함되는지 확인한다. |
| OPSW-003 추출기로 `web/public/traces/s2.json`을 만들고 검증·결정성 테스트를 통과한다. | 스키마를 확인하고, 두 번 생성한 바이트와 커밋 대상 JSON이 같은지 검사한다. |

## E — Entities

- 시나리오 State 필드는 `inquiry`(고객 문의), `category`(분류 결과), `response`(처리 안내)다.
- `graph.edges[]`의 `source`, `target`, `conditional`, `label`로 가능한 경로를 표현한다.
- `initialState`와 `steps[]`의 `activeNodes`, `updates`, `state`, `caption`으로 실제 선택 경로를 표현한다.

## A — Approach

중복 결제 문의를 고정 입력으로 사용한다. 분류 노드는 `FakeListChatModel`의 고정 응답인 `환불`을 `category`에 기록한다. 라우터는 이 값을 읽고, `path_map`은 `환불`, `기술지원`, `일반`을 각각 `refund`, `technical_support`, `general`에 매핑한다. 각 처리 노드는 대응하는 안내를 반환하고 종료로 연결된다. 규칙 기반 텍스트 분류를 추가할 필요 없이 LangGraph의 라우팅과 State 관계를 보여줄 수 있다.

## S — Structure

- `scenarios/s2_support.py`에 State와 노드 함수, 라우터를 정의한다. 기존 `ID`, `TITLE`, `CONCEPT`, `INITIAL_STATE`, `CAPTIONS`, `NODES`, `build_graph` 계약을 따른다.
- `scenarios/tests/test_support.py`에서 그래프 구조, 라우팅, 캡션, 유효한 추출 결과와 바이트 결정성을 검사한다.
- `web/public/traces/s2.json`은 `uv run python -m scenarios.export_trace scenarios.s2_support`로 생성한다.
- 기존 `langgraph`와 `langchain-core`를 사용한다. 새 의존성 없음.

## O — Operations

1. 시나리오 그래프와 분류를 작성한다. `test_support.py`에서 분류 값과 세 엣지, 각 종료 연결, 시연에서 선택된 단일 경로를 검증한다.
2. trace를 내보낸다. `test_support.py`에서 라벨, 캡션, 유효성, 두 번 추출한 바이트와 버전 관리 대상 파일의 일치를 검사한다. `uv run python -m trace_schema.validate web/public/traces/*.json`을 실행한다.

## N — Norms

`AGENTS.md` 5절을 따른다. 사용자에게 보이는 노드 라벨, 문의, 응답, 캡션은 한국어로 작성한다.

## S — Safeguards

`AGENTS.md` 2절을 따른다. 기존 추출기와 스키마 계약을 유지한다. 시연은 분류와 환불 두 단계에서 종료된다.

## 변경 이력

- 2026-12-01 최초 작성
