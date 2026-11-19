# spdd-analysis

## 목적

기능 요구사항을 읽고, 구현 전에 도메인 개념·관련 코드·위험·설계 방향을 정리한 분석 문서를 만든다. **코드는 작성하지 않는다.**

## 입력

- 대상 ID (예: `spdd-analysis OPSW-003`)
- `requirements/<ID>-*.md`
- `AGENTS.md`, 설계 문서 `docs/superpowers/specs/2026-11-19-langgraph-state-visualizer-design.md`
- 현재 코드베이스

## 출력

- `spdd/analysis/<ID>-<YYYYMMDDHHmm>-Analysis-<이름>.md`
- 형식: `spdd/template/analysis.md`
- `<이름>`은 요구사항 파일명의 이름 부분을 그대로 쓴다.

## 절차

1. 현재 브랜치를 확인한다. `feat/<ID>-<이름>`이 아니면 최신 `main`에서 그 브랜치를 만든다: `git switch main && git pull && git switch -c feat/<ID>-<이름>` (이미 있으면 `git switch feat/<ID>-<이름>`)
2. `requirements/<ID>-*.md`를 읽는다. 요구사항이 참고하는 설계 문서의 절도 읽는다.
3. 요구사항의 도메인 키워드(예: trace, step, node, state, timeline)로 코드베이스를 검색해 관련 파일을 찾고 읽는다.
4. `trace_schema/trace.schema.json`과 관련이 있으면 반드시 읽고, 이 기능이 어떤 필드를 쓰는지 적는다.
5. `spdd/template/analysis.md`의 모든 섹션을 채운다. 설계 방향 후보는 2개 이상 적고 하나를 추천한다.
6. 출력 경로에 저장하고 커밋한다: `docs(<ID>): 분석 문서`
7. 사용자가 나중에 열린 질문에 답하면, 그 답을 분석 문서의 "열린 질문" 아래에 `답:`으로 적고 "없음"으로 바꾼 뒤 커밋한다.

## 멈춰야 할 때

- `requirements/<ID>-*.md`가 없거나 둘 이상이면 멈추고 사용자에게 알린다.
- 요구사항이 trace 형식 변경을 요구하면, 분석은 끝내되 "trace 형식 변경 필요 — 팀 합의 필요"를 열린 질문 맨 위에 적는다.

## 완료 보고

- 저장한 파일 경로
- 추천한 설계 방향 한 줄
- 열린 질문 목록 (없으면 "없음"). 열린 질문이 없으면 다음 단계로 `spdd-reasons-canvas <ID>`를 안내한다.
