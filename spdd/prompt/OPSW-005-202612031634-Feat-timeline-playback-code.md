# OPSW-005 타임라인·재생·코드 패널·캡션 — REASONS Canvas

- ID: OPSW-005
- 요구사항: requirements/OPSW-005-timeline-playback-code.md
- 분석: spdd/analysis/OPSW-005-202612031613-Analysis-timeline-playback-code.md
- 작성일: 2026-12-03
- 담당: noveeda

## R — Requirements

| 인수 조건 | 확인 방법 |
|---|---|
| 처음·이전·자동 재생/일시정지·다음·끝 버튼과 드래그 가능한 진행 막대 | 이전·다음 버튼이 한 단계씩 이동하고 양 끝에서 비활성인지 확인 |
| 자동 재생 속도 0.5x / 1x / 2x | 가짜 타이머로 속도별 진행 확인 |
| 단계에 맞는 State 스냅샷 | 이동 후 State 패널에 전달된 값 확인 |
| 경계를 넘지 않고 마지막에서 자동 정지 | 처음·끝과 타이머 정지 확인 |
| prism-react-renderer로 source 전체 표시, 모든 활성 nodeCode 줄 강조 및 스크롤 | 병렬 강조와 코드 영역 내부 스크롤 확인. Chrome 1280×720에서 여행 계획 선택 후 선택기와 재생 버튼 표시 확인 |
| 타임라인 바로 위에 현재 caption 표시 | 단계 이동 후 캡션 확인 |
| 시나리오 변경 시 0단계 | 재생 중 다른 시나리오를 골라 초기화 확인 |
| App 한 곳에서 재생 상태 관리, 전역 상태 라이브러리 금지 | App의 상태와 패널 props 확인 |
| 경계 및 자동 정지 Vitest 검증 | npm --prefix web test |

## E — Entities

Trace의 source와 nodeCode의 startLine, endLine을 사용한다. steps의 배열 위치를 현재 단계로 사용하고 activeNodes, caption, state를 각 패널에 반영한다.

## A — Approach

App의 기존 상태에 재생 여부와 배속을 추가한다. 기본 간격은 1초다. 단계 또는 속도가 바뀌면 타이머를 갱신하고 마지막 단계에 닿거나 시나리오를 변경하면 정지한다. 코드 패널은 활성 범위를 모두 강조하고 첫 활성 줄이 코드 영역 밖에 있을 때 그 영역만 세로로 스크롤한다. 타임라인은 코드 패널 위에 배치한다.

## S — Structure

- web/src/App.tsx에서 단계 경계, 재생 타이머와 시나리오 초기화를 관리한다.
- web/src/panels/TimelinePanel.tsx에서 진행 막대, 버튼, 속도 입력과 캡션을 표시한다.
- web/src/App.test.tsx에서 단계 이동, 재생, 속도, 상태 연동을 확인한다.
- web/src/panels/CodePanel.tsx 및 CodePanel.test.tsx에서 Python 소스와 병렬 강조 및 스크롤을 다룬다.
- web/package.json, web/package-lock.json에 Python 구문 강조용 prism-react-renderer 2.4.1을 기록한다.

## O — Operations

1. 타임라인과 재생을 구현한다. 완료 확인은 App.test.tsx에서 이전·다음 한 단계 이동과 경계, 탐색, 재생 정지, 배속, State 연동, 캡션과 시나리오 초기화 테스트다.
2. 코드 패널을 구현한다. 완료 확인은 CodePanel.test.tsx에서 전체 소스, 병렬 강조, 강조 갱신과 코드 영역 내부 스크롤 테스트, 여행 계획 선택 후 재생 버튼 표시 확인 및 웹 빌드다.

## N — Norms

AGENTS.md 5절을 따른다. 재생 버튼과 입력의 접근 가능한 이름은 한국어로 제공한다.

## S — Safeguards

AGENTS.md 2절을 따른다. GraphPanel과 StatePanel의 props 및 trace 스키마는 유지한다.

## 변경 이력

- 2026-12-03 최초 작성
- 2026-12-03 자동 재생과 별도로 한 단계씩 앞으로 이동할 수 있도록 다음 단계 버튼을 추가한다.
- 2026-12-03 시나리오 선택 시 코드 영역만 스크롤하고 재생 버튼을 바로 쓸 수 있도록 타임라인을 코드 위로 이동한다.
