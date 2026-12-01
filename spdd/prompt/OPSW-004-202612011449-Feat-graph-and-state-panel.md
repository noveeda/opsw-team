# OPSW-004 그래프 뷰와 State 패널 — REASONS Canvas

- ID: OPSW-004
- 요구사항: `requirements/OPSW-004-graph-and-state-panel.md`
- 분석: `spdd/analysis/OPSW-004-202612011449-Analysis-graph-and-state-panel.md`
- 작성일: 2026-12-01
- 담당: Joo0201 (Codex)

> 변경은 `spdd-prompt-update` 또는 `spdd-sync`를 사용한다.

## R — Requirements

| 인수 조건 | 확인 방법 |
|---|---|
| React Flow로 `graph.nodes`, `graph.edges`를 그리고 dagre로 좌표를 자동 배치한다. | 그래프 변환 테스트와 브라우저에서 순차·병렬 trace 확인 |
| 실행 중은 강조색, 완료는 흐리게, 미실행은 기본 스타일로 표시한다. | 실행 상태 우선순위 및 화면 스타일 확인 |
| 병렬 단계에서는 `activeNodes`의 노드가 모두 강조된다. | s3 첫 단계의 세 노드를 확인 |
| 조건부 엣지(`conditional: true`)는 점선과 `label`을 표시한다. | 조건부·일반 엣지가 섞인 픽스처로 확인 |
| State 패널은 현재 단계의 `state`를 표시한다. | 단계 변경에 따라 재렌더링하고 표시값을 확인 |
| 추가·변경 필드를 초록으로 표시한다. 0단계는 `initialState`와 비교한다. | 0단계와 후속 단계에서 변경·동일 필드 확인 |
| 두 패널은 현재 단계 번호를 받는다. 재생 상태는 OPSW-005 상위 컴포넌트가 관리한다. | 기존 `{ trace, stepIndex }` 호출로 웹 빌드 및 재렌더링 테스트 |
| 실행 상태와 변경 필드 계산을 Vitest로 검증한다. | `npm --prefix web test` |

## E — Entities

- `Trace.graph.nodes[]`의 `id`, `label`과 `graph.edges[]`의 `source`, `target`, `conditional`, `label`을 사용한다.
- `Trace.steps[]`의 `activeNodes`, `state`와 `Trace.initialState`로 강조를 계산한다. `stepIndex`는 OPSW-002가 전달하는 배열 위치다.

## A — Approach

패널에서 표시 상태를 입력으로부터 계산한다. 현재 단계의 실행이 과거 완료 이력보다 우선한다. dagre는 그래프가 바뀔 때 배치하고, 단계 전환 시 강조만 갱신한다. State는 최상위 필드별로 JSON 값을 구조적으로 비교한다. 배열의 순서는 의미가 있고 객체 키 순서는 의미가 없다.

## S — Structure

- `web/src/panels/GraphPanel.tsx`에서 React Flow 캔버스와 표시 상태를 연결한다.
- `web/src/panels/graphView.ts`와 `graphView.test.ts`에서 실행 상태, dagre 좌표와 엣지 스타일 변환을 다룬다.
- `web/src/App.test.tsx`에서 React Flow가 사용하는 브라우저 `ResizeObserver`를 jsdom 테스트에 제공한다.
- `web/src/panels/StatePanel.tsx`, `StatePanel.test.tsx`, `stateChanges.ts`, `stateChanges.test.ts`에서 현재 값 표시와 변경 필드 계산을 다룬다.
- `web/package.json`, `web/package-lock.json`에 `@xyflow/react@13.0.3`(그래프 렌더링), `@dagrejs/dagre@3.1.4`(자동 배치)를 추가한다.

## O — Operations

1. State 스냅샷과 변경 필드 표시를 구현한다. `stateChanges.test.ts`에서 초기값 비교, 중첩 값과 키 순서, 추가된 필드를 검증한다. `StatePanel.test.tsx`에서 단계 전환과 초록 강조를 확인한다.
2. 그래프 변환과 실행 강조를 구현한다. `graphView.test.ts`에서 병렬 실행, 재실행 우선순위, 되감기, 좌표와 조건부 엣지를 확인한다. `App.test.tsx`의 기존 패널 통합 테스트를 실행하고, 웹 빌드 후 순차·병렬 trace를 브라우저에서 확인한다.

## N — Norms

`AGENTS.md` 5절을 따른다. 단계 전환은 기존 `{ trace, stepIndex }`의 재렌더링으로 확인한다.

## S — Safeguards

`AGENTS.md` 2절을 따른다. 기존 두 패널의 props와 trace 스키마를 유지한다. 재생 조작과 노드 편집은 범위 밖이다.

## 변경 이력

- 2026-12-01 최초 작성
- 2026-12-01 React Flow를 연결한 뒤 jsdom에 없는 브라우저 API를 제공하도록 통합 테스트 범위를 명시.
