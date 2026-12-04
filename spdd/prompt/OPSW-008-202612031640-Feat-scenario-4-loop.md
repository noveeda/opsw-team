# OPSW-008 코드 작성·리뷰 — REASONS Canvas

- ID: OPSW-008
- 요구사항: `requirements/OPSW-008-scenario-4-loop.md`
- 분석: `spdd/analysis/OPSW-008-202612031640-Analysis-scenario-4-loop.md`
- 작성일: 2026-12-03
- 담당: noveeda (Codex)

> 변경할 때는 `spdd-prompt-update` 또는 `spdd-sync`를 사용한다.

## R — Requirements

| 인수 조건 | 확인 방법 |
|---|---|
| 작성자 → 비평가 → 수정 필요면 작성자로 돌아감 → 통과하면 종료 | 그래프 구조와 실제 스트림 순서 검증 |
| 2~3회 반복 후 통과로 끝난다 | 세 번의 작성·리뷰와 최종 통과 검증 |
| State의 반복 횟수는 작성자 실행 시 1 증가하고 비평 단계에서는 유지된다 | 작성 단계에서 증가하고 해당 리뷰 동안 유지되는 iteration 검증 |
| 종료 조건이 조건부 엣지 라벨에 보인다 | 수정 필요, 통과 라벨과 목적지 검증 |
| 같은 노드가 여러 단계에 다시 등장해도 그래프 뷰·코드 패널이 올바르게 강조된다 | 실제 trace로 노드 재실행 표시 및 반복 노드의 코드 범위를 검증하고 OPSW-005 통합본에서 코드 강조 확인 |
| OPSW-003 추출기로 s4.json 생성, 검증 및 결정성 테스트를 통과한다 | 생성 파일과 두 차례의 추출 결과를 바이트 단위로 비교 |
| 일정이 밀리면 이 기능부터 제외한다 | 기존 시나리오나 스키마 변경 없이 이 PR만 제외 가능 |

## E — Entities

시나리오 State에는 `task`, `iteration`, `draft`, `feedback`, `verdict`가 있다. 기존 trace의 `graph.edges[].conditional`, `label`, `steps[].activeNodes`, `state`, `updates`, `caption`, `source`, `nodeCode`를 사용한다.

## A — Approach

입력 문자열의 앞뒤 공백을 제거하고 소문자로 변환하는 함수 예제를 세 차례에 걸쳐 작성한다. 작성자는 이전 초안에 적용된 처리를 유지하면서 비평가가 요청한 처리를 추가해 가짜 모델의 응답을 정하고, 비평가는 초안에서 요구사항 반영 여부를 판단해 가짜 모델로 피드백을 반환한다. 비평가의 판정으로 작성자 재실행 또는 종료를 선택한다.

## S — Structure

- `scenarios/s4_code_review.py`: 상태, 작성·리뷰 노드, 분기, 캡션.
- `scenarios/tests/test_code_review.py`: 실행·종료·추출 테스트.
- `web/public/traces/s4.json`: 공통 추출기가 생성하는 trace.
- `web/src/panels/graphView.test.ts`: 생성된 trace로 반복 노드 강조 확인.
- 새 의존성 없음.

## O — Operations

1. 순환 그래프와 반복 단계 구현. 완료 확인: `test_code_review_rotates_and_ends`에서 노드와 라벨, 세 번의 반복, 앞선 피드백 반영 및 종료 검증. 같은 반복 횟수에서 피드백만 바꾸면 다음 초안의 처리가 달라지는지 별도 테스트로 확인.
2. trace 생성과 재실행 계약 검증. 완료 확인: `test_code_review_trace_is_deterministic`에서 두 출력과 공개 파일의 일치, 코드 범위와 캡션 검증. `graphView.test.ts`에서 실제 trace의 노드 재실행 강조 확인.

## N — Norms

AGENTS.md 5절을 따른다. 라벨, 캡션, 리뷰 문구는 한국어로 표시한다.

## S — Safeguards

AGENTS.md 2절을 따른다. FakeListChatModel만 쓰고, 기존 스키마와 추출기를 그대로 사용한다.

## 변경 이력

- 2026-12-03 최초 작성
- 2026-12-03 이전 피드백에 따라 다음 초안이 달라지도록 명시하고, 작성자 실행 시에만 반복 횟수가 증가한다고 정리한다.
