# AGENTS.md — 팀 공통 규칙

이 파일은 Claude Code와 Codex가 함께 읽는 **유일한 규칙 원본**이다. 규칙을 바꾸려면 이 파일만 고친다.

## 1. 프로젝트

LangGraph의 **공유 State**를 중심으로, 여러 에이전트가 협업하는 흐름을 노드-엣지 다이어그램 위에서 단계별로 재생해 보여주는 교육용 데모 웹사이트. 설계 문서: `docs/superpowers/specs/2026-11-19-langgraph-state-visualizer-design.md`

## 2. 절대 규칙

- 실제 LLM 호출과 API 키 사용 금지. 시나리오는 langchain-core의 가짜 채팅 모델로만 실행한다.
- 웹은 `web/public/traces/*.json`만 읽는다. Python 코드나 결과물에 직접 의존하지 않는다.
- trace 형식을 바꿀 때는 `trace_schema/`(스키마·검증기·테스트)를 먼저 바꾸고, Canvas를 거친다.
- 새 의존성은 Canvas의 Structure에 적고 PR에서 승인받는다.
- Python 파일 I/O는 항상 `encoding="utf-8"`. 파일을 쓸 때는 `newline="\n"`도 붙인다. (Windows 기본값은 cp949 인코딩, CRLF 줄바꿈이라 trace 결정성이 깨진다)

## 3. 기술 스택

| 영역 | 오픈소스 | 용도 |
|---|---|---|
| 시나리오 실행 | LangGraph | 시나리오 그래프 정의·실행, state 스냅샷 |
| 시나리오 실행 | LangChain (langchain-core) | 가짜 채팅 모델로 정해진 응답 반환 |
| 웹 | React + TypeScript | UI |
| 웹 | Vite | 빌드·개발 서버 |
| 웹 | React Flow (@xyflow/react) | 노드-엣지 다이어그램 |
| 웹 | dagre (@dagrejs/dagre) | 다이어그램 자동 배치 |
| 웹 | Tailwind CSS | 스타일 |
| 웹 | prism-react-renderer | 코드 패널 구문 강조 |
| 테스트 | Vitest, pytest | 웹 / Python 테스트 |
| 도구 | uv, jsonschema | Python 패키지 관리, trace 검증 |

## 4. 폴더 구조

```
AGENTS.md / CLAUDE.md   # AI 도구 공통 규칙 (Codex는 AGENTS.md, Claude Code는 CLAUDE.md → @AGENTS.md)
requirements/        # 기능별 요구사항 (OPSW-NNN-*.md)
spdd/
  commands/          # SPDD 커맨드 원본 (spdd-*.md)
  template/          # 분석, REASONS Canvas, 테스트 시나리오 템플릿
  analysis/          # 분석 문서
  prompt/            # REASONS Canvas
trace_schema/        # trace JSON 스키마·검증기 (Python ↔ 웹의 유일한 계약)
scenarios/           # Python: LangGraph 시나리오 + trace 추출 (s1_blog.py … , export_trace.py, tests/)
web/                 # Vite + React 앱 (public/traces/*.json)
tests/               # 레포 구조 검사
docs/                # 설계 문서, 계획
```

## 5. 코딩 규칙 (Norms)

- UI 문구는 한국어, 식별자·파일명은 영어.
- TypeScript strict, 함수형 컴포넌트. 전역 상태 라이브러리는 쓰지 않는다. 재생 상태는 상위 컴포넌트 하나에서 관리한다.
- 파일은 UTF-8, LF (`.editorconfig`, `.gitattributes` 참고).
- 테스트를 먼저 쓰고, 실패를 확인한 뒤 구현한다.
- trace JSON은 결정적이어야 한다. 같은 스크립트를 다시 실행하면 바이트 단위로 같은 결과가 나와야 한다.

## 6. SPDD 절차

SPDD 원문: Thoughtworks, "Structured-Prompt-Driven Development (SPDD)", https://martinfowler.com/articles/structured-prompt-driven/

| 커맨드 | 입력 → 출력 | 출력 위치 |
|---|---|---|
| `spdd-analysis` | 요구사항 + 코드 → 분석 문서 | `spdd/analysis/` |
| `spdd-reasons-canvas` | 분석 → REASONS Canvas | `spdd/prompt/` |
| `spdd-generate` | Canvas → 코드 + 테스트 (Operations 순서대로) | 코드 위치 |
| `spdd-prompt-update` | 요구사항 변경 → Canvas 갱신 → 바뀐 부분 재생성 | `spdd/prompt/` |
| `spdd-sync` | 코드 변경(리팩터링 등) → Canvas에 반영 | `spdd/prompt/` |
| `spdd-code-review` | Canvas + diff → 의도와 어긋난 부분 지적 | 대화로 보고 |

- 파일명: `<ID>-<YYYYMMDDHHmm>-<Type>-<이름>.md`. ID는 `OPSW-NNN`, Type은 `Analysis` / `Feat` / `Test` / `Fix` 중 하나. 예: `OPSW-003-202611201030-Feat-trace-exporter.md`
- Canvas는 손으로 직접 고치지 않는다. AI 대화(커맨드)를 통해서만 고친다.
- 로직을 수정할 때는 `spdd-prompt-update`로 Canvas를 먼저 고친다. 이미 구현된 코드가 있으면 이 커맨드가 바뀐 Operation만 다시 구현한다. 아직 코드가 없으면(생성 전 Canvas 검토 단계) Canvas만 고치고, 이후 `spdd-generate`로 처음부터 구현한다.
- 리팩터링은 코드를 먼저 고치고 `spdd-sync`를 실행한다.
- **기능 코드만** Canvas를 거친다. 레포 세팅·CI·설정 파일은 일반 PR로 처리한다.

## 7. SPDD 커맨드 호출 규칙

사용자가 `spdd-<이름> <대상>`이라고 말하면 (앞에 `/`를 붙이지 않는다. 붙이면 각 도구가 자체 명령으로 해석해 "알 수 없는 명령"이 된다) `spdd/commands/spdd-<이름>.md`를 읽고 그 지시를 그대로 따른다. 해당 파일이 없으면 추측하지 말고 없다고 답한다.

## 8. Git 규칙

- 기능마다 GitHub Issue → 브랜치 → PR → 다른 팀원 1명 승인 → `main` 머지. `main`에 직접 푸시하지 않는다.
- 브랜치: `feat/OPSW-NNN-<이름>` (설정 작업은 `chore/OPSW-NNN-<이름>`)
- 커밋 메시지: Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`, `test:`, `refactor:`)
- PR 하나 = Canvas 하나 + 그 Canvas로 만든 코드. PR 본문에 Issue 번호와 Canvas 경로를 적는다.
- PR 본문은 `.github/pull_request_template.md` 형식을 그대로 쓴다. 체크리스트는 **실제로 실행해서 통과를 확인한 항목만** `[x]`로 체크하고, 관계없는 항목은 `[x] … — 해당 없음`으로 적는다. 실행하지 않은 항목을 체크하지 않는다.

## 9. 검증 명령

```bash
uv sync                                                      # 처음 한 번
uv run pytest                                                # Python 전체 테스트
uv run python -m trace_schema.validate web/public/traces/*.json  # trace 검증
npm --prefix web test                                        # 웹 테스트 (OPSW-002 이후)
npm --prefix web run build                                   # 웹 빌드 (OPSW-002 이후)
```
