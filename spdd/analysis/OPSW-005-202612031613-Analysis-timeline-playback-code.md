# OPSW-005 타임라인·재생·코드 패널·캡션 — 분석

- ID: OPSW-005
- 요구사항: requirements/OPSW-005-timeline-playback-code.md
- 작성일: 2026-12-03

## 요구사항 요약

처음, 이전, 재생·일시정지, 끝 버튼과 진행 막대로 단계를 선택한다.
자동 재생은 0.5x, 1x, 2x를 지원하고 마지막 단계에서 멈춘다.
현재 캡션, State 스냅샷, Python 소스와 활성 노드의 줄을 같은 단계 기준으로 표시한다.
시나리오를 바꾸면 0단계로 돌아가며, 재생 상태는 App에서 관리하고 단계 경계는 Vitest로 검증한다.

## 도메인 개념

단계 번호는 steps 배열의 위치다. 병렬 단계의 activeNodes에는 여러 노드가 들어간다.
nodeCode의 startLine과 endLine은 양 끝을 포함하는 1부터 시작하는 소스 줄 번호다.

## 관련 기존 코드

| 경로 | 관련 내용 |
|---|---|
| web/src/App.tsx | 선택한 trace와 stepIndex를 관리하고 패널에 전달 |
| web/src/panels/TimelinePanel.tsx | 단계 입력과 재생 조작을 구현할 위치 |
| web/src/panels/CodePanel.tsx | 전체 소스와 활성 줄을 표시할 위치 |
| web/src/App.test.tsx | 시나리오 선택 및 패널 간 단계 연동 테스트 |
| trace_schema/trace.schema.json | source, nodeCode, steps의 activeNodes, caption, state 계약 |

## 위험 요소

타이머가 시나리오나 속도가 바뀐 뒤에도 남으면 다른 단계에 영향을 준다.
병렬 단계에서는 모든 범위를 강조하고 첫 활성 줄로 스크롤해야 한다.
단계 번호와 소스 줄 번호의 시작점이 달라 경계 테스트가 필요하다.

## 설계 방향

| 후보 | 장점 | 단점 |
|---|---|---|
| App의 기존 상태와 단계마다 정리하는 타이머 | 기존 패널 계약을 이어가고 변경이 작음 | 여러 재생 상태 전환을 통합 테스트로 확인해야 함 |
| App 내부 reducer | 재생 상태 전환을 한곳에 정리하고 순수 함수 테스트 가능 | 기존 단계 상태와 선택 처리까지 옮겨야 함 |

추천: 기존 App 상태를 유지한다. 패널은 입력과 표시를 담당하고 App에서 단계 경계와 타이머를 관리한다.

## 열린 질문

없음
