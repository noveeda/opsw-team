# OPSW-007 시나리오 3 — 여행 계획 REASONS Canvas

- ID: OPSW-007
- 요구사항: `requirements/OPSW-007-scenario-3-parallel.md`
- 분석: `spdd/analysis/OPSW-007-202611271129-Analysis-scenario-3-parallel.md`
- 작성일: 2026-11-27
- 담당: @leesoochan85 (Codex)

> 이 Canvas는 `spdd-prompt-update` 또는 `spdd-sync`로 갱신한다.

## R — Requirements

| ID | 인수 조건 | 확인 방법 |
|---|---|---|
| R1 | `scenarios/s3_travel.py`에서 항공·숙소·맛집 에이전트를 병렬 실행한 뒤 취합 노드를 실행한다. | `test_travel_graph_combines_parallel_recommendations`에서 세 노드의 반환을 확인하고 취합 결과에 모두 포함되는지 확인한다. |
| R2 | 병렬 3노드가 같은 단계의 `activeNodes`에 함께 들어간다. | `test_travel_trace_shows_reducer`에서 첫 단계에 세 ID, 다음 단계에 `gather`가 있는지 확인한다. |
| R3 | reducer가 있는 State 필드가 있어서 노드별 `updates`와 합쳐진 `state`가 다르게 보인다. | `test_travel_trace_shows_reducer`에서 노드별 추천 한 항목과 병합된 추천 세 항목을 비교한다. |
| R4 | 캡션이 세 에이전트가 각자 반환한 값을 reducer가 합쳤다는 것을 설명한다. | `test_travel_trace_shows_reducer`에서 병렬 단계 캡션과 취합 단계 캡션을 확인한다. |
| R5 | OPSW-003 추출기로 `web/public/traces/s3.json`을 만들고 검증·결정성 테스트를 통과한다. | `test_travel_export_is_byte_deterministic`에서 별도 프로세스로 두 번 추출한 결과를 커밋 대상 파일과 바이트 단위로 비교하고 스키마 검증을 실행한다. |

## E — Entities

- `TravelState`에는 여행지 `destination`, `Annotated[list[str], operator.add]` 추천 목록 `recommendations`, 최종 계획 `itinerary`가 있다.
- 노드 ID는 `flight`, `food`, `hotel`, `gather`다. 세 추천 노드는 `destination`을 읽고 `recommendations`에 한 항목씩 반환한다. `gather`는 공유 State의 추천 목록을 읽고 `itinerary`를 반환한다.
- Trace의 `id`는 `s3`, `title`은 `여행 계획`이다. `concept`는 병렬 실행과 reducer를 나타낸다. `graph`, `source`, `nodeCode`, `initialState`는 기존 추출기가 채운다.
- 첫 단계의 `updates`에는 추천 한 항목씩, `state`에는 세 항목을 합친 목록이 들어간다. 두 번째 단계의 `updates`에는 `gather`가 반환한 `itinerary`가 들어간다. 두 단계 모두 `index`, `activeNodes`, `caption`을 가진다.

## A — Approach

목록을 합치는 `operator.add`로 노드별 반환값과 병합 결과를 드러낸다. 유형별 객체를 합치는 방식은 별도 reducer가 필요하다. `START`에서 세 에이전트로 분기하고, 세 노드를 한 엣지 호출의 선행 노드로 지정해 취합에 필요한 완료 조건을 표현한다. 취합 노드는 공유 State의 추천을 읽어 여행 계획을 조립한다.

## S — Structure

| 경로 | 역할 |
|---|---|
| `scenarios/s3_travel.py` | 메타데이터와 제주 여행 입력, 캡션, `TravelState`, 독립적인 `FakeListChatModel`로 고정 응답을 반환하는 에이전트, 취합 노드, `build_graph()` |
| `scenarios/tests/test_travel.py` | 실제 그래프 실행, 가짜 모델 사용, trace의 그래프와 단계, 검증 및 바이트 결정성 테스트 |
| `web/public/traces/s3.json` | `scenarios.export_trace` CLI로 생성하는 시나리오 3 trace |

기존 LangGraph, langchain-core, OPSW-003 추출기와 trace 검증기를 사용한다. 웹 로더는 이미 `s3.json` 경로를 읽는다.

## O — Operations

1. **여행 시나리오 그래프** — 세 추천 노드와 취합 노드를 정의하고, 초기 입력과 단계별 캡션을 제공한다. 완료 확인은 `test_travel_graph_combines_parallel_recommendations`, `test_travel_agents_use_fake_models`다.
2. **여행 trace 생성 및 검증** — `uv run python -m scenarios.export_trace scenarios.s3_travel`로 `s3.json`을 생성한다. 완료 확인은 `test_travel_trace_shows_reducer`, `test_travel_export_is_byte_deterministic`, Python 전체 테스트, 전체 공개 trace 검증, 웹 테스트 및 빌드다.

## N — Norms

`AGENTS.md`의 코딩 규칙(5절)을 따른다.

- 추천, 해설, 노드 라벨은 한국어로 작성한다. State 필드와 노드 ID는 영어로 작성한다.
- 병렬 노드의 완료 순서에 독립적인 결과를 사용하고, 추출기가 정렬한 `activeNodes`와 LangGraph가 반환한 state를 그대로 기록한다.

## S — Safeguards

`AGENTS.md`의 절대 규칙(2절)을 따른다.

- 세 추천 에이전트는 고정 응답을 가진 `FakeListChatModel`을 쓴다. 취합은 reducer가 합친 세 항목에서 계획을 조립한다.
- 항공·숙소·맛집 세 노드와 취합 노드로 구성한다. 동적 병렬 분기는 범위 밖이다.
- 기존 trace 스키마와 OPSW-003 CLI 계약을 사용한다.

## 변경 이력

- 2026-11-27 최초 작성
