# <ID> <기능 이름> — REASONS Canvas

- ID: OPSW-NNN
- 요구사항: `requirements/OPSW-NNN-<이름>.md`
- 분석: `spdd/analysis/<분석 파일>.md`
- 작성일: YYYY-MM-DD
- 담당: <이름> (<AI 도구>)

> 이 Canvas는 손으로 직접 고치지 않는다. 바꿀 때는 `spdd-prompt-update`(요구사항 변경) 또는 `spdd-sync`(코드 쪽 변경)를 쓴다.

## R — Requirements

해결할 문제와 완료 기준(Definition of Done). 요구사항 문서의 인수 조건을 그대로 옮기고, 각 항목이 어떻게 확인되는지 적는다.

## E — Entities

이 기능에 등장하는 도메인 엔티티와 관계. (예: Trace, Step, Node, Edge, State) 필드 이름은 `trace_schema/trace.schema.json`과 일치시킨다.

## A — Approach

요구사항을 충족하는 전략. 고려한 대안과 고른 이유를 한두 줄로 적는다.

## S — Structure

시스템에서 이 변경이 들어갈 위치. 만들거나 고칠 파일 경로, 컴포넌트·모듈 간 의존 관계, 새 의존성(있다면 이름·버전·이유).

## O — Operations

구체적이고 테스트로 확인할 수 있는 구현 단계. `spdd-generate`는 이 순서대로 하나씩 구현한다.

1. <단계> — 완료 확인: <테스트 이름 또는 명령과 기대 결과>
2. <단계> — 완료 확인: <…>

## N — Norms

`AGENTS.md`의 코딩 규칙(5절)을 따른다. 이 기능에만 추가로 적용할 규칙:

- (없으면 "없음")

## S — Safeguards

`AGENTS.md`의 절대 규칙(2절)을 따른다. 이 기능에서 절대 어기면 안 되는 제약(불변식, 성능, 보안):

- (없으면 "없음")

## 변경 이력

- YYYY-MM-DD 최초 작성
