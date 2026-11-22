---
name: 기능
about: requirements/ 문서 하나에 대응하는 기능 작업
labels: feature
---

## 한 줄 요약

<!-- 무엇을 왜 만드는지 한 문장 -->

## 담당 · 일정 · 순서

- **담당**:
- **일정**:
- **먼저 끝나야 하는 것**: <!-- 예: #3 trace 추출기. 없으면 "없음" -->
- **이 작업을 기다리는 것**: <!-- 예: #9 배포. 없으면 "없음" -->

## 시작 전에 읽을 문서 (위에서부터 순서대로)

| 문서 | 볼 부분 | 왜 읽나 |
|---|---|---|
| `requirements/OPSW-NNN-<이름>.md` | 전체 | 이 작업의 인수 조건 |
| 설계 문서 `docs/superpowers/specs/…-design.md` | <!-- 절 번호 --> | |
| `CONTRIBUTING.md` | 2절 SPDD 순서, 3절 Git 흐름, 5절 절대 금지 | 팀 작업 규칙 |
| `AGENTS.md` | 2절 절대 규칙, 5절 코딩 규칙 | AI 도구가 따르는 규칙 원본 |

## 할 일 (순서대로)

1. 처음이라면 `README.md`의 "프로젝트 셋업" 절을 따라 하고 "셋업 확인 체크리스트" 통과
2. `git switch main` → `git pull --ff-only`
3. AI 도구에 `spdd-analysis OPSW-NNN` → 분석 문서의 "열린 질문"에 답하기
4. `spdd-reasons-canvas OPSW-NNN` → Canvas 생성 (손으로 고치지 않음)
5. 브랜치 푸시 → GitHub의 **Compare & pull request** → `Closes #N`, Canvas 경로 입력 → **Create draft pull request** → 팀원에게 Canvas 검토 요청
6. `spdd-generate <Canvas 경로>`
7. `CONTRIBUTING.md` 6절의 검증 명령 실행
8. `spdd-code-review <Canvas 경로>` → "승인 가능"이 아니면 수정. Canvas와 다르게 만들었으면 `spdd-sync`
9. PR 체크리스트 채우기 → **Ready for review** → 리뷰어 지정 → 승인 후 "Create a merge commit"

## 완료 기준

<!-- requirements 문서의 인수 조건 중 핵심을 체크박스로. 전체 목록은 요구사항 문서 링크 -->
- [ ]

## 다른 작업과의 약속 (바꾸면 다른 사람이 깨짐)

<!-- 예: trace 형식, 패널 props, 시나리오 파일 형식. 없으면 "없음" -->
-

## 막히면

- AI가 규칙과 다르게 행동하면: "AGENTS.md를 다시 읽고 따라 해"라고 말하기
- 무엇을 해야 할지 모르겠으면: 이 Issue에 댓글로 질문 (막힌 단계 번호를 적어 주세요)
