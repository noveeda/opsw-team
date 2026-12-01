# OPSW-004 그래프 뷰와 State 패널 — 분석

- ID: OPSW-004
- 요구사항: `requirements/OPSW-004-graph-and-state-panel.md`
- 작성일: 2026-12-01

## 요구사항 요약

React Flow로 trace 그래프를 그리고 dagre로 노드를 배치한다. 현재 단계의 모든 실행 노드를 강조하고 이전 단계에서 실행된 노드는 흐리게 표시한다. 조건부 엣지에는 점선과 분기 라벨을 표시한다.
State 패널은 단계 종료 시점의 스냅샷을 표시하고, 직전 스냅샷에 비해 추가되거나 값이 달라진 필드를 초록색으로 강조한다.
두 패널은 기존 단계 입력을 사용한다. 노드 상태 계산과 변경 필드 계산은 Vitest로 확인한다.

## 도메인 개념

- 슈퍼스텝의 `activeNodes`에는 여러 노드가 포함될 수 있다. 반복 시나리오에서는 같은 노드가 여러 단계에 등장할 수 있다.
- `steps[].state`는 단계 종료 직후의 전체 State다. 0단계의 비교 기준은 `initialState`다.
- 조건부 엣지는 `conditional`로 판별하고 `label`로 분기 조건을 읽는다.

## 관련 기존 코드

| 경로 | 관련 내용 |
|---|---|
| `web/src/App.tsx`, `spdd/prompt/OPSW-002-202611211710-Feat-web-skeleton.md` | 두 패널에 `{ trace, stepIndex }`를 전달한다. |
| `web/src/panels/GraphPanel.tsx`, `web/src/panels/StatePanel.tsx` | 구현할 자리 표시 컴포넌트다. |
| `web/src/trace.ts`, `trace_schema/trace.schema.json` | `graph.nodes[].id/label`, `graph.edges[].source/target/conditional/label`, `initialState`, `steps[].activeNodes/state` 계약을 정의한다. |
| `web/public/traces/s1.json`, `web/public/traces/s3.json` | 순차 실행과 병렬 실행을 확인할 수 있다. |
| `docs/superpowers/specs/2026-11-19-langgraph-state-visualizer-design.md` §5.2 | 강조 규칙과 화면 구성을 정의한다. |

## 위험 요소

- 이전 실행 이력을 UI 상태로 누적하면 뒤로 이동하거나 시나리오를 바꿀 때 표시가 어긋난다.
- 현재 단계에서 재실행된 노드는 완료 이력에도 등장한다. 현재 실행 표시가 우선해야 한다.
- JSON 배열과 객체는 값으로 비교해야 한다. 객체 키의 순서만 달라진 경우에는 동일하다.
- 순환과 병렬 구조에서 노드와 분기 라벨이 읽히는지 확인해야 한다.

## 설계 방향

| 후보 | 장점 | 단점 |
|---|---|---|
| A. 패널에서 trace와 현재 단계로 표시 상태를 계산 | 탐색 방향에 상관없이 동일한 결과를 내고 규칙을 단위 테스트하기 쉽다. | 단계가 바뀔 때 이전 단계의 실행 이력을 읽는다. |
| B. 상위 컴포넌트에서 표시 상태를 계산하고 패널에 전달 | 상위 컴포넌트에서 여러 뷰의 파생 값을 모을 수 있다. | 패널 props 계약 변경과 OPSW-005 협의가 필요하다. |

추천은 A다. 레이아웃은 그래프가 바뀔 때 계산하고, 단계가 바뀌면 노드와 State의 강조만 다시 계산한다.

## 열린 질문

없음
