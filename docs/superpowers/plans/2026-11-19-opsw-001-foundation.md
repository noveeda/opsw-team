# OPSW-001 팀 협업 기반 세팅 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

> **2026-11-21 정정:** 팀 AI 도구는 Claude Code와 Codex 두 가지로 확정됐다. 이 계획에 남은 Gemini CLI 관련 항목(`.gemini/settings.json`, Task 3의 `gemini -p` 확인)은 실행 당시 기록이며, 이후 `GEMINI.md`·`.gemini/`는 삭제했다.

**Goal:** 세 명이 서로 다른 AI 도구(Claude Code / Codex / Gemini CLI)로 SPDD 방식의 기능 개발을 바로 시작할 수 있도록 레포의 공통 규칙, SPDD 커맨드·템플릿, trace JSON 계약, 기능별 요구사항, 협업 장치(PR·Issue 템플릿, CI)를 갖춘다.

**Architecture:** 이 계획은 설계 문서 §7의 **1일차 A 담당 작업**만 다룬다. 이후 기능(OPSW-002~009)은 이 계획으로 구현하지 않는다. 각 담당자가 여기서 만든 `requirements/` 문서를 입력으로 `spdd-analysis → spdd-reasons-canvas → spdd-generate` 과정을 거쳐 구현한다. 규칙 원본은 `AGENTS.md` 하나이고, Python과 웹 사이의 유일한 인터페이스는 `trace_schema/trace.schema.json`과 그 검증기다.

**Tech Stack:** Python 3.12 + uv, jsonschema, pytest, GitHub Actions. 웹 스택(React/Vite 등)은 OPSW-002에서 도입한다.

**Spec:** `docs/superpowers/specs/2026-11-19-langgraph-state-visualizer-design.md`

## Global Constraints

- 규칙 원본은 `AGENTS.md` 하나. `CLAUDE.md`는 `@AGENTS.md` 한 줄, `.gemini/settings.json`은 `{"context": {"fileName": ["AGENTS.md"]}}`
- SPDD 커맨드 원본은 `spdd/commands/spdd-*.md` (평범한 마크다운). 도구별 네이티브 래퍼(`.claude/commands`, `.gemini/commands`, `.agents/skills`)는 만들지 않는다 (설계 §8 빌더 재량 → 결정: YAGNI, 문장 호출로 충분)
- SPDD 커맨드는 정확히 6개: `spdd-analysis`, `spdd-reasons-canvas`, `spdd-generate`, `spdd-prompt-update`, `spdd-sync`, `spdd-code-review`
- SPDD 파일명: `<ID>-<YYYYMMDDHHmm>-[<Type>]-<이름>.md`, Type ∈ `Analysis` / `Feat` / `Test` / `Fix`, ID 형식 `OPSW-NNN`
- Canvas는 손으로 직접 고치지 않음. 로직 변경은 Canvas 먼저 → `spdd-generate`, 리팩터링은 코드 먼저 → `spdd-sync`
- 기능 코드만 Canvas + PR을 거치고, 레포 세팅·CI·설정은 일반 PR
- 브랜치 `feat/OPSW-NNN-<이름>` (설정 작업은 `chore/…`), PR로만 `main` 머지, 팀원 1명 승인, Conventional Commits
- UI 문구 한국어, 식별자·파일명 영어
- 파일은 UTF-8, LF. Python에서 파일을 열 때는 항상 `encoding="utf-8"` (팀원 Windows 기본 인코딩 cp949 대비)
- Python 패키지 관리는 uv, 루트 `pyproject.toml` 하나 (OPSW-003에서 langgraph 등 추가). `requires-python = ">=3.11"`

## Review Focus

1. **한글이 든 trace 파일을 Windows에서 읽기** — 기본 인코딩이 cp949라 깨질 수 있음 → UTF-8로 정상 로드돼야 함 (Task 2 `test_load_trace_reads_korean_utf8`)
2. **병렬 단계(시나리오 3)** — `activeNodes` 2개 이상, `updates`에 노드별 값 → 유효해야 함 (Task 2 `test_parallel_step_is_valid`)
3. **노드가 빈 dict를 반환한 단계** — `updates: {"x": {}}` → 유효해야 함 (Task 2 `test_empty_update_is_valid`)
4. **추출기 버그로 `updates`에 실행되지 않은 노드가 들어감** — 오류로 잡혀야 함 (Task 2 `test_update_from_inactive_node_is_error`)
5. **어떤 AI 도구가 AGENTS.md를 못 읽음** (설정 경로 오타 등) — 세 도구 모두 같은 규칙으로 답해야 함 (Task 3 Step 4의 CLI 3종 확인)

---

## File Structure

```
.gitignore / .gitattributes / .editorconfig     # Task 1
.vscode/extensions.json, .vscode/settings.json  # Task 1
pyproject.toml, uv.lock                         # Task 2
trace_schema/
  __init__.py
  trace.schema.json        # JSON Schema (draft 2020-12) — 형식 규칙
  validate.py              # load_trace / validate_trace / CLI — 형식 + 상호참조 규칙
  examples/s1.sample.json  # 손으로 만든 임시 trace (OPSW-002/004/005 개발용)
  tests/test_validate.py
AGENTS.md, CLAUDE.md, .gemini/settings.json     # Task 3
spdd/
  commands/spdd-*.md (6개)                      # Task 4
  template/{analysis,reasons-canvas,test-scenarios}.md
  analysis/.gitkeep, prompt/.gitkeep
tests/test_repo_layout.py                       # Task 4, 5 — 문서 구조 린트
requirements/OPSW-002 … OPSW-009 (*.md 8개)     # Task 5
.github/pull_request_template.md                # Task 6
.github/ISSUE_TEMPLATE/feature.md
.github/workflows/ci.yml
```

---

### Task 1: 레포 위생 파일 + 설계 문서 커밋

**Files:**
- Create: `.gitignore`, `.gitattributes`, `.editorconfig`, `.vscode/extensions.json`, `.vscode/settings.json`
- Commit 포함: `docs/superpowers/specs/2026-11-19-langgraph-state-visualizer-design.md`, 이 계획 파일

**Interfaces:**
- Produces: 모든 이후 작업이 따르는 줄바꿈(LF)·인코딩(UTF-8)·들여쓰기 규칙

- [ ] **Step 1: 작업 브랜치 생성**

Run: `git switch -c chore/OPSW-001-foundation`
Expected: `Switched to a new branch 'chore/OPSW-001-foundation'`

- [ ] **Step 2: 파일 작성**
  - `.gitignore`: `node_modules/`, `dist/`, `.venv/`, `__pycache__/`, `.pytest_cache/`, `.superpowers/`, `.env`, `.DS_Store`
  - `.gitattributes`: `* text=auto eol=lf`
  - `.editorconfig`: root=true; `[*]` utf-8, lf, insert_final_newline, indent 2 spaces; `[*.py]` indent 4
  - `.vscode/extensions.json` recommendations: `editorconfig.editorconfig`, `esbenp.prettier-vscode`, `dbaeumer.vscode-eslint`, `bradlc.vscode-tailwindcss`, `ms-python.python`, `charliermarsh.ruff`
  - `.vscode/settings.json`: `editor.formatOnSave: true`, `files.eol: "\n"`, `files.encoding: "utf8"`, `[python]` 기본 포매터 `charliermarsh.ruff`, `[typescript][typescriptreact][json]` 기본 포매터 `esbenp.prettier-vscode`

- [ ] **Step 3: 확인**

Run: `git check-ignore -v .superpowers/x node_modules/x` → 두 줄 모두 `.gitignore` 규칙으로 출력
Run: `git status --short` → `.superpowers/`가 목록에 없음

- [ ] **Step 4: Commit**

```bash
git add .gitignore .gitattributes .editorconfig .vscode docs/superpowers
git commit -m "chore: 레포 공통 설정과 설계 문서 추가"
```

---

### Task 2: Trace JSON 계약 — 스키마, 검증기, 샘플

**Files:**
- Create: `pyproject.toml` (uv), `trace_schema/__init__.py`, `trace_schema/trace.schema.json`, `trace_schema/validate.py`, `trace_schema/examples/s1.sample.json`
- Test: `trace_schema/tests/test_validate.py`

**Interfaces:**
- Produces (OPSW-003 추출기 테스트, CI가 사용):
  - `load_trace(path: str | pathlib.Path) -> dict` — UTF-8로 읽음
  - `validate_trace(trace: dict) -> list[str]` — 오류 메시지 목록, 빈 목록이면 유효
  - CLI: `uv run python -m trace_schema.validate <file> [<file> ...]` — 오류 있으면 파일별 메시지 출력 후 exit 1, 없으면 exit 0
- Produces (웹, OPSW-002/004/005가 사용): `trace_schema/examples/s1.sample.json`

**Trace 형식 결정** (설계 §6.3 기반, 이 계획에서 확정한 것 포함):

| 필드 | 형식 | 비고 |
|---|---|---|
| `id` | string, `^s\d+$` | |
| `title`, `concept` | string, 비어 있지 않음 | 한국어 |
| `graph.nodes[]` | `{id, label}` | START/END 포함. id는 LangGraph 실제 이름 `__start__`, `__end__`, 라벨은 `START`, `END` **[이 계획의 결정]** |
| `graph.edges[]` | `{source, target, conditional: bool, label: string \| null}` | |
| `source` | string | 시나리오 .py 전체 |
| `nodeCode` | `{<nodeId>: {startLine, endLine}}` | 정수 ≥1, startLine ≤ endLine. `__start__`/`__end__`를 뺀 모든 노드에 필수 |
| `initialState` | object | 그래프 입력값. 첫 단계의 변경분 강조 기준 **[이 계획의 결정 — 설계에 없던 필드. 이게 없으면 0단계 diff를 계산할 수 없음]** |
| `steps[]` | `{index, activeNodes[], caption, updates, state}` | `index`는 0부터 연속. `activeNodes` 1개 이상. `caption` 비어 있지 않음. `updates`는 `{<nodeId>: object}` |
| 최상위 | `additionalProperties: false` | 형식이 몰래 바뀌는 것을 막음 |

상호참조 규칙 (`validate_trace`가 JSON Schema 다음에 검사):
- 엣지의 source/target, `nodeCode` 키, `activeNodes` 원소는 모두 `graph.nodes`의 id여야 함
- `updates`의 키는 그 단계 `activeNodes`의 부분집합이어야 함
- `nodeCode`의 `endLine`은 `source`의 줄 수 이하
- `steps[i].index == i`

샘플 `s1.sample.json`: 시나리오 1(블로그 글 작성). 노드 `__start__`, `researcher`(리서처), `writer`(작가), `reviewer`(검토자), `__end__`. 일렬 엣지 4개(모두 `conditional: false`). `initialState = {"topic": "LangGraph 입문"}`. 단계 3개: researcher가 `notes`(문자열 3개 목록) 추가 → writer가 `draft` 추가 → reviewer가 `review` 추가. `source`는 그럴듯한 30줄 안팎 Python 문자열(실제 실행은 안 해도 됨, OPSW-003에서 진짜로 교체됨). 캡션은 단계별 한국어 한 문장.

- [ ] **Step 1: uv 프로젝트 초기화**

Run: `uv init --bare --name opsw-team && uv add jsonschema && uv add --dev pytest`
그다음 `pyproject.toml`에 `[tool.pytest.ini_options] testpaths = ["trace_schema/tests", "tests"]` 추가 (`tests/`는 Task 4에서 생김)
Expected: `uv.lock` 생성

- [ ] **Step 2: 실패하는 테스트 작성** — `trace_schema/tests/test_validate.py`

`valid_trace()` 픽스처는 `load_trace(examples/s1.sample.json)`의 deep copy. 테스트:

```python
def test_sample_is_valid(): assert validate_trace(valid_trace()) == []
def test_load_trace_reads_korean_utf8(tmp_path):
    p = tmp_path / "t.json"; p.write_bytes(json.dumps({"title": "블로그 글 작성"}, ensure_ascii=False).encode("utf-8"))
    assert load_trace(p)["title"] == "블로그 글 작성"
def test_missing_caption_is_error():          # steps[0]에서 caption 삭제 → 오류 1개 이상
def test_unknown_top_level_field_is_error():  # trace["extra"] = 1 → 오류
def test_edge_to_unknown_node_is_error():     # 오류 메시지에 해당 노드 id 포함
def test_update_from_inactive_node_is_error():# steps[0].updates["reviewer"] = {} → 오류, 메시지에 "reviewer"
def test_parallel_step_is_valid():            # steps[1].activeNodes=["writer","reviewer"], updates 둘 다 → []
def test_empty_update_is_valid():             # steps[2].updates={"reviewer": {}} → []
def test_node_code_beyond_source_is_error():  # nodeCode.writer.endLine = 줄수+1 → 오류
def test_non_sequential_index_is_error():     # steps[1].index = 5 → 오류
def test_missing_node_code_for_agent_is_error(): # nodeCode에서 "writer" 삭제 → 오류
def test_cli_exit_codes(tmp_path):            # 샘플 → returncode 0; caption 뺀 파일 → returncode 1
```

- [ ] **Step 3: 실패 확인**

Run: `uv run pytest trace_schema -v`
Expected: FAIL (ImportError: `trace_schema.validate` 없음)

- [ ] **Step 4: 구현** — `trace.schema.json`(위 표), `validate.py`(`jsonschema.Draft202012Validator`로 형식 오류 수집 후, 형식이 통과했을 때만 상호참조 규칙 검사), `examples/s1.sample.json`(위 설명), `__init__.py`(빈 파일)

- [ ] **Step 5: 통과 확인**

Run: `uv run pytest trace_schema -v` → 12 passed
Run: `uv run python -m trace_schema.validate trace_schema/examples/s1.sample.json; echo $?` → `0`

- [ ] **Step 6: Commit**

```bash
git add pyproject.toml uv.lock trace_schema
git commit -m "feat: trace JSON 스키마와 검증기, 시나리오1 샘플 추가"
```

---

### Task 3: 공통 규칙 AGENTS.md와 도구별 연결

**Files:**
- Create: `AGENTS.md`, `CLAUDE.md`, `.gemini/settings.json`

**Interfaces:**
- Consumes: Task 2의 검증 CLI 명령, `trace_schema/` 경로
- Produces: 세 AI 도구가 공통으로 읽는 규칙. Task 4 커맨드 파일은 이 문서의 "SPDD 커맨드 호출 규칙"에 따라 실행됨

- [ ] **Step 1: `AGENTS.md` 작성** — 한국어, 아래 섹션을 이 순서로. 값은 설계 문서에서 그대로 옮긴다.
  1. **프로젝트 한 줄 소개** + 설계 문서 경로
  2. **절대 규칙**: 실제 LLM 호출·API 키 금지 / 웹은 `web/public/traces/*.json`만 읽음 / trace 형식 변경은 `trace_schema/`를 먼저 바꾸고 Canvas를 거침 / 새 의존성은 Canvas Structure에 적고 PR 승인 / Python 파일 I/O는 `encoding="utf-8"`
  3. **기술 스택**: 설계 §6.1 표 그대로
  4. **폴더 구조**: 설계 §6.2 트리 + `trace_schema/`
  5. **코딩 규칙(Norms)**: 설계 §6.4 + Global Constraints의 언어 규칙
  6. **SPDD 절차**: 6개 커맨드 표(이름 / 입력 → 출력 / 파일 위치), 파일명 규칙, Canvas 운영 규칙 4가지, "기능 코드만 Canvas" 규칙, SPDD 원문 링크
  7. **SPDD 커맨드 호출 규칙**: "사용자가 `spdd-<이름> <대상>` 또는 `/spdd-<이름> <대상>`이라고 말하면 `spdd/commands/spdd-<이름>.md`를 읽고 그 지시를 그대로 따른다. 파일이 없으면 추측하지 말고 없다고 답한다."
  8. **Git 규칙**: 브랜치명, Issue → 브랜치 → PR → 리뷰 1명 → 머지, Conventional Commits, PR 하나 = Canvas 하나 + 그 코드
  9. **검증 명령**: `uv run pytest`, `uv run python -m trace_schema.validate web/public/traces/*.json`, (OPSW-002 이후) `npm --prefix web test`, `npm --prefix web run build`

- [ ] **Step 2: `CLAUDE.md`** = `@AGENTS.md` 한 줄. **`.gemini/settings.json`** = `{"context": {"fileName": ["AGENTS.md"]}}`

- [ ] **Step 3: 세 도구가 같은 규칙을 읽는지 확인** (레포 루트에서)

같은 질문 Q = `"이 프로젝트에서 REASONS Canvas 파일은 어느 폴더에 저장해? 폴더 경로만 한 줄로 답해."`
Run: `claude -p "$Q"` / `codex exec "$Q"` / `gemini -p "$Q"`
Expected: 세 출력 모두 `spdd/prompt/` 포함. 하나라도 다르면 그 도구의 설정 파일 경로·형식을 고치고 다시 확인

- [ ] **Step 4: Commit**

```bash
git add AGENTS.md CLAUDE.md .gemini
git commit -m "docs: 세 AI 도구 공통 규칙 AGENTS.md 추가"
```

---

### Task 4: SPDD 템플릿과 커맨드 6개

**Files:**
- Create: `spdd/template/analysis.md`, `spdd/template/reasons-canvas.md`, `spdd/template/test-scenarios.md`, `spdd/commands/spdd-{analysis,reasons-canvas,generate,prompt-update,sync,code-review}.md`, `spdd/analysis/.gitkeep`, `spdd/prompt/.gitkeep`
- Test: `tests/test_repo_layout.py`

**Interfaces:**
- Consumes: `AGENTS.md`의 커맨드 표·파일명 규칙 (Task 3)
- Produces: 팀원이 OPSW-002~009에서 실행할 커맨드

**템플릿 내용**
- `reasons-canvas.md`: 머리말(ID, 제목, 관련 요구사항 파일, 분석 파일, 작성일) + 7개 섹션 `## R — Requirements`, `## E — Entities`, `## A — Approach`, `## S — Structure`, `## O — Operations`, `## N — Norms`, `## S — Safeguards`. 각 섹션에 무엇을 쓰는지 한 줄 안내(원 글 정의). Operations는 번호 목록, 각 항목에 "완료 확인 방법" 칸. Norms·Safeguards에는 AGENTS.md를 따른다는 기본 문장 + 이 기능만의 추가 항목 칸
- `analysis.md`: 요구사항 요약 / 도메인 개념 / 관련 기존 코드(경로) / 위험 요소 / 설계 방향 후보와 추천 / 열린 질문
- `test-scenarios.md`: 시나리오 표(이름, 입력, 기대 결과, 종류: 정상·경계·오류)

**커맨드 파일 공통 형식** (6개 모두): `# spdd-<이름>` / `## 목적` / `## 입력` / `## 출력 (파일 경로·이름 규칙)` / `## 절차`(번호 목록) / `## 멈춰야 할 때`(사용자에게 묻고 진행하지 않는 조건) / `## 완료 보고`(무엇을 출력하는지)

커맨드별 핵심 (절차에 반드시 들어갈 것):
- `spdd-analysis`: `requirements/<ID>-*.md` 읽기 → 요구사항의 도메인 키워드로 코드 검색 → `spdd/template/analysis.md` 형식으로 `spdd/analysis/<ID>-<시각>-[Analysis]-<이름>.md` 저장. 코드 작성 금지
- `spdd-reasons-canvas`: 분석 문서(+요구사항) → `spdd/template/reasons-canvas.md` 형식으로 `spdd/prompt/<ID>-<시각>-[Feat]-<이름>.md`. Operations는 각각 테스트로 확인 가능한 크기. 분석의 열린 질문이 남아 있으면 멈춤
- `spdd-generate`: Canvas의 Operations를 순서대로 하나씩 — 테스트 먼저 → 구현 → 테스트 통과 확인. Norms·Safeguards 위반 금지. Canvas에 없는 기능 추가 금지. Canvas와 코드가 충돌하면 멈추고 `spdd-prompt-update`를 제안. 끝나면 AGENTS.md의 검증 명령 실행
- `spdd-prompt-update`: 바뀐 요구사항을 받아 영향받는 Canvas 섹션만 수정(변경 이력 한 줄을 Canvas 끝에 추가) → 바뀐 Operations만 `spdd-generate`
- `spdd-sync`: `git diff`로 코드 변경 확인 → Canvas의 Structure/Operations/Norms 중 어긋난 부분만 갱신, 변경 이력 추가. 코드 수정 금지
- `spdd-code-review`: Canvas + `git diff main...HEAD` → Canvas 의도(R·O·N·S)와 어긋난 지점을 파일:줄로 나열, Canvas에 없는데 추가된 것 나열. 코드 수정 금지

- [ ] **Step 1: 실패하는 테스트 작성** — `tests/test_repo_layout.py`

```python
COMMANDS = ["analysis", "reasons-canvas", "generate", "prompt-update", "sync", "code-review"]
SECTIONS = ["## 목적", "## 입력", "## 출력", "## 절차", "## 멈춰야 할 때", "## 완료 보고"]

def test_every_command_file_exists_with_sections():   # 6개 파일 존재 + SECTIONS 전부 포함
def test_agents_md_lists_exactly_these_commands():    # AGENTS.md 안의 `spdd-xxx` 이름 집합 == COMMANDS (여분·누락 없음)
def test_canvas_template_has_reasons_sections():      # "## R — Requirements" … "## S — Safeguards" 7개가 이 순서로
def test_commands_reference_only_existing_templates():# 커맨드 파일 안의 `spdd/template/*.md` 경로가 모두 실제로 존재
```
(모든 파일 읽기는 `encoding="utf-8"`)

- [ ] **Step 2: 실패 확인** — Run: `uv run pytest tests -v` → 4 FAIL

- [ ] **Step 3: 템플릿 3개, 커맨드 6개, `.gitkeep` 2개 작성** (위 내용대로)

- [ ] **Step 4: 통과 확인** — Run: `uv run pytest -v` → Task 2의 12개 + 4 passed

- [ ] **Step 5: Commit**

```bash
git add spdd tests
git commit -m "docs: SPDD 커맨드 6종과 템플릿 추가"
```

---

### Task 5: 기능별 요구사항 문서 OPSW-002 ~ 009

**Files:**
- Create: `requirements/OPSW-00N-<이름>.md` 8개
- Modify: `tests/test_repo_layout.py` (테스트 1개 추가)

**Interfaces:**
- Consumes: Task 2 trace 형식, Task 4 커맨드
- Produces: 각 담당자의 `spdd-analysis` 입력

**문서 형식**: `# OPSW-00N <제목>` / `담당: <A|B|C> (<도구>)` / `일정: <일차>` / `## 유저 스토리` (~로서 ~하고 싶다, 왜냐하면 ~) / `## 인수 조건` (체크 가능한 항목) / `## 범위 밖` / `## 참고` (설계 문서 절 번호)

| 파일 | 담당·일정 | 인수 조건 핵심 (설계 문서 근거) |
|---|---|---|
| `OPSW-002-web-skeleton.md` | C, 1~2일 | Vite+React+TS strict+Tailwind, ESLint/Prettier, Vitest 동작 / `public/traces/`의 trace 목록을 읽어 시나리오 드롭다운 / 대시보드 4영역(그래프·State·코드·타임라인+캡션) 빈 자리 배치(§5.2) / `trace_schema/examples/s1.sample.json`을 `web/public/traces/s1.json`으로 복사해 사용 / trace용 TS 타입이 `trace.schema.json`과 일치 |
| `OPSW-003-trace-exporter.md` | B, 2~3일 | `scenarios/export_trace.py` + `scenarios/s1_blog.py` / 가짜 LLM(langchain-core)만 사용 / 출력이 `trace_schema.validate` 통과 / 두 번 실행 결과가 바이트 단위로 같음(결정성) / 캡션 수 ≠ 단계 수면 실패 / `web/public/traces/s1.json` 교체 / 슈퍼스텝 1개 = 단계 1개(§6.3) |
| `OPSW-004-graph-and-state-panel.md` | C, 2~3일 | React Flow + dagre 자동 배치 / 실행 중=강조색, 완료=흐리게, 미실행=기본 / 조건부 엣지는 점선 + 라벨 / State 패널은 직전 단계(0단계는 `initialState`) 대비 추가·변경 필드를 초록 강조 / 병렬 단계에서 여러 노드 동시 강조 |
| `OPSW-005-timeline-playback-code.md` | A, 2~3일 | ⏮ ◀ ▶ ⏭, 진행 막대 드래그, 0.5x/1x/2x 자동 재생 / 단계 이동 시 그 시점 state 스냅샷 표시 / 코드 패널: `source` 전체를 prism-react-renderer로 표시, 실행 중 노드의 `nodeCode` 줄 강조·스크롤 / 캡션 한 줄 + 시나리오 `concept` 표시 / 재생 상태는 상위 컴포넌트 하나에서 관리(전역 상태 라이브러리 금지) |
| `OPSW-006-scenario-2-routing.md` | A, 4~5일 | 고객 문의: 분류 → 환불/기술지원/일반 중 하나, 한 번 라우팅 후 종료(루프 없음) / 조건부 엣지 라벨 / 한 실행에서 경로 하나 |
| `OPSW-007-scenario-3-parallel.md` | B, 4~5일 | 여행 계획: 항공·숙소·맛집 병렬 → 취합 / reducer가 있는 필드(예: 목록 누적)로 "노드별 반환값 ≠ 합쳐진 state"가 보임 / 병렬 3노드가 같은 단계 |
| `OPSW-008-scenario-4-loop.md` | C, 4~5일 | 코드 작성 ↔ 비평가 반복, 2~3회 후 통과로 종료 / state에 반복 횟수 필드 / 종료 조건이 조건부 엣지 라벨에 보임 / 일정 밀리면 이 기능부터 제외(§5.1) |
| `OPSW-009-pages-deploy.md` | A, 6일 | `main` 머지 시 GitHub Actions로 GitHub Pages 배포 / Vite `base`를 레포 경로에 맞춤 / 배포 URL에서 시나리오 4개(또는 3개) 재생 확인 |

- [ ] **Step 1: 실패하는 테스트 추가** — `tests/test_repo_layout.py`

```python
def test_requirements_docs_have_required_sections():
    files = sorted(Path("requirements").glob("OPSW-*.md"))
    assert [f.name[:8] for f in files] == [f"OPSW-00{n}" for n in range(2, 10)]
    for f in files:  # "## 유저 스토리", "## 인수 조건", "## 범위 밖", "## 참고", "담당:" 모두 포함
```

- [ ] **Step 2: 실패 확인** — Run: `uv run pytest tests -v -k requirements` → FAIL

- [ ] **Step 3: 요구사항 8개 작성** (위 표대로, 인수 조건은 체크박스 `- [ ]`)

- [ ] **Step 4: 통과 확인** — Run: `uv run pytest -v` → all passed

- [ ] **Step 5: Commit**

```bash
git add requirements tests
git commit -m "docs: 기능별 요구사항 OPSW-002~009 추가"
```

---

### Task 6: 협업 장치 — PR·Issue 템플릿, CI

**Files:**
- Create: `.github/pull_request_template.md`, `.github/ISSUE_TEMPLATE/feature.md`, `.github/workflows/ci.yml`

**Interfaces:**
- Consumes: `uv run pytest`, `trace_schema.validate` CLI (Task 2), `npm --prefix web …` (OPSW-002 이후)

- [ ] **Step 1: 템플릿 작성**
  - PR 템플릿: `Closes #<이슈>` / Canvas 경로 / 변경 요약 / 체크리스트(`uv run pytest` 통과, 웹 테스트·빌드 통과(해당 시), Canvas와 코드 동기화됨, 새 의존성 있으면 Canvas Structure에 기재)
  - Issue 템플릿 `feature.md`: front matter(`name: 기능`, `labels: feature`) + 요구사항 파일 경로 / 담당 / 일정
- [ ] **Step 2: `ci.yml`** — `on: pull_request, push(main)`. job `python`: checkout → `astral-sh/setup-uv` → `uv sync` → `uv run pytest` → trace 파일이 있으면 검증(`if: hashFiles('web/public/traces/*.json') != ''`). job `web`: checkout → setup-node(Node 24) → `if: hashFiles('web/package.json') != ''`인 단계에서만 `npm ci`, `npm test`, `npm run build` (`working-directory: web`)
- [ ] **Step 3: 로컬 확인** — Run: `uv run pytest -v` → all passed. Run: `uv run --with pyyaml python -c "import yaml; yaml.safe_load(open('.github/workflows/ci.yml', encoding='utf-8')); print('ok')"` → `ok`
- [ ] **Step 4: Commit**

```bash
git add .github
git commit -m "chore: PR·Issue 템플릿과 CI 추가"
```

---

### Task 7: 원격 반영 (사용자 확인 필수)

외부에 공개되는 작업이라 **각 단계 전에 사용자에게 확인**받는다.

- [ ] **Step 1: 푸시하고 PR 생성** — `git push -u origin chore/OPSW-001-foundation` → `gh pr create --base main --title "chore: OPSW-001 팀 협업 기반 세팅" --body-file <PR 본문>`. 본문은 PR 템플릿 형식, 끝에 attribution 줄
- [ ] **Step 2: CI 확인** — Run: `gh pr checks --watch` → `python`, `web` 모두 pass (`web`은 단계 생략으로 pass)
- [ ] **Step 3: Issue 8개 생성** — `requirements/OPSW-00N-*.md`마다 `gh issue create --title "OPSW-00N <제목>" --label feature --body "<요구사항 파일 경로, 담당, 일정>"`. `feature` 라벨이 없으면 먼저 `gh label create feature`
- [ ] **Step 4: 팀원에게 전달할 것 정리** — PR 링크, 리뷰 요청(설계 §7: trace 형식은 세 명이 함께 리뷰), 각자 첫 명령(`uv sync` 후 `spdd-analysis OPSW-00N`)
