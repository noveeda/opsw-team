# OPSW-006 고객 문의 처리 — 분석

- ID: OPSW-006
- 요구사항: `requirements/OPSW-006-scenario-2-routing.md`
- 작성일: 2026-12-01

## 요구사항 요약

분류 노드가 고객 문의를 읽고 State에 분류값을 기록한다. `add_conditional_edges`가 해당 값으로 환불, 기술지원, 일반 중 한 노드를 선택한다.
그래프에는 세 조건부 엣지와 라벨이 표시된다. 시연은 한 경로만 실행하고, 각 단계에서 읽은 값과 분기 이유를 캡션으로 설명한다.
OPSW-003의 추출기가 시나리오를 실행하여 검증 가능한 결정적 `s2.json`을 생성한다.

## 도메인 개념

- 조건부 엣지의 라우터는 분류 노드의 반환값이 반영된 State에서 `category`를 읽는다.
- LangGraph의 `path_map` 키와 대상 노드 ID를 구분하면 추출된 그래프에 분기 라벨이 표시된다.
- 그래프에는 가능한 경로가 모두 들어 있고, `steps[].activeNodes`에는 실제 실행된 노드만 들어 있다.

## 관련 기존 코드

| 경로 | 관련 내용 |
|---|---|
| `scenarios/s1_blog.py`, `scenarios/s3_travel.py` | 시나리오 모듈 계약과 가짜 채팅 모델 사용 예시 |
| `scenarios/export_trace.py` | `build_graph`·`NODES`·`CAPTIONS`를 사용하여 스냅샷과 도식, 코드 범위를 추출 |
| `scenarios/tests/test_travel.py` | 시나리오의 실행, 추출 결과, 바이트 결정성 테스트 예시 |
| `trace_schema/trace.schema.json` | `graph.edges[].source/target/conditional/label`, `initialState`, `steps[].activeNodes/updates/state/caption` 계약 |
| `docs/superpowers/specs/2026-11-19-langgraph-state-visualizer-design.md` §5.1 | 조건부 분기 한 번으로 끝나는 교육 시나리오 |

## 위험 요소

- 분기 키와 대상 노드 ID가 같으면 조건 라벨을 얻지 못할 수 있다.
- 분류 이후 여러 핸들러를 실행하거나 분류로 복귀하면 시연 의도와 달라진다.
- 재사용되는 가짜 모델의 응답 순서에 의존하면 실행 간 결과가 달라질 수 있다.
- 고정 캡션은 정해진 시연 입력의 실제 두 단계와 일치해야 한다.

## 설계 방향

| 후보 | 장점 | 단점 |
|---|---|---|
| A. 고정 환불 문의와 가짜 분류 응답으로 분류 후 라우팅 | 기존 시나리오의 가짜 모델 계약을 따르고 분기 결과를 쉽게 설명할 수 있다. | 시연 입력을 바꿀 때 가짜 응답과 캡션을 맞춰야 한다. |
| B. 문의 문자열의 키워드를 규칙으로 분류 | 여러 가상 입력으로 경로를 바로 검증하기 쉽다. | 문자열 분류 규칙이 교육 범위를 늘리고 기존 가짜 모델 예시와 달라진다. |

추천은 A다. 중복 결제 문의를 환불로 보내는 흐름을 고정하고, 세 분기 매핑은 테스트에서 확인한다.

## 열린 질문

없음
