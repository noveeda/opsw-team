# opsw-team — LangGraph 공유 State 시각화 데모

오픈소스SW 팀 프로젝트. 여러 AI 에이전트가 LangGraph로 협업하는 흐름을 노드-엣지 다이어그램 위에서 **단계별로 재생**해 보여주는 교육용 웹사이트입니다.

에이전트들은 서로 직접 대화하지 않습니다. 대신 그래프 바깥의 **공유 State**를 읽고 써서 이어집니다. 단계마다 실행 중인 노드, State에서 바뀐 필드, 그 노드의 실제 코드, 한 줄 해설을 함께 보여줘서 사이트만 보고도 이 구조를 이해할 수 있게 하는 것이 목표입니다.

| # | 시나리오 | 보여주는 개념 |
|---|---|---|
| 1 | 블로그 글 작성 (리서처 → 작가 → 검토자) | StateGraph, 노드, 엣지, 노드는 State의 일부만 반환 |
| 2 | 고객 문의 처리 (분류 → 환불/기술지원/일반) | 조건부 엣지, 라우팅 |
| 3 | 여행 계획 (항공·숙소·맛집 병렬 → 취합) | 병렬 실행, reducer |
| 4 | 코드 작성·리뷰 (작성자 ↔ 비평가 반복) | 순환, 종료 조건 |

실제 LLM은 호출하지 않습니다. 시나리오는 **진짜 LangGraph 코드**를 정해진 답을 돌려주는 가짜 모델로 실행하고, 그 기록을 웹이 재생합니다. 그래서 화면에 보이는 State 변화는 실제 LangGraph 동작과 같습니다.

## 데모와 배포

배포 예정 주소: [LangGraph 공유 State 시각화 데모](https://noveeda.github.io/opsw-team/).

배포 전 저장소의 **Settings → Pages → Build and deployment → Source**를 **GitHub Actions**로 설정합니다. 이 저장소에서 Pages를 사용할 수 있는 요금제가 필요합니다. 설정 후 `main`에 변경 사항이 병합되면 Actions의 **Deploy to GitHub Pages** 워크플로가 실행됩니다.

### 사용 오픈소스

| 용도 | 프로젝트 | 라이선스 |
|---|---|---|
| 시나리오 및 가짜 모델 | LangGraph, LangChain Core | MIT |
| 웹 UI 및 그래프 | React, React Flow, dagre, Tailwind CSS | MIT |
| 코드 구문 강조 (#5) | prism-react-renderer | MIT |
| 빌드 | Vite | MIT |
| 타입 검사 | TypeScript | Apache-2.0 |
| 테스트 및 trace 검증 | Vitest, pytest, jsonschema | MIT |
| Python 패키지 관리 | uv | MIT 또는 Apache-2.0 |

## 프로젝트 파이프라인

### 데이터 흐름

```mermaid
flowchart LR
    A["scenarios/s*.py<br/>LangGraph + 가짜 LLM"] -->|export_trace.py| B["web/public/traces/*.json<br/>단계별 State 기록"]
    S["trace_schema/<br/>스키마·검증기"] -. 형식 검증 .-> B
    B --> C["web/<br/>React + React Flow"]
    C -->|GitHub Actions| D["GitHub Pages<br/>정적 사이트"]
```

1. **시나리오 실행** (Python): `scenarios/`의 LangGraph 그래프를 가짜 LLM으로 실행합니다.
2. **trace 추출**: 슈퍼스텝마다 실행된 노드, 노드별 반환값, 합쳐진 State를 JSON으로 저장합니다.
3. **검증**: `trace_schema/`의 스키마와 검증기가 형식을 확인합니다. Python과 웹 사이의 유일한 약속입니다.
4. **재생** (웹): 웹은 trace JSON만 읽어 다이어그램·State·코드·타임라인으로 보여줍니다.
5. **배포**: `main`에 머지되면 GitHub Pages로 배포됩니다. 서버도 API 키도 필요 없습니다.

### 개발 흐름 (SPDD)

팀원마다 다른 AI 도구(Claude Code, Codex)를 써도 결과가 일관되도록 [SPDD(Structured-Prompt-Driven Development)](https://martinfowler.com/articles/structured-prompt-driven/)로 개발합니다.

```mermaid
flowchart LR
    I["Issue<br/>requirements/OPSW-NNN"] --> AN["spdd-analysis<br/>분석 문서"]
    AN --> CV["spdd-reasons-canvas<br/>REASONS Canvas"]
    CV --> GEN["spdd-generate<br/>테스트 → 코드"]
    GEN --> PR["PR + 리뷰 1명"]
    PR --> CI["CI 통과"] --> M["main 머지"]
```

작업 규칙은 [CONTRIBUTING.md](CONTRIBUTING.md)를 보세요.

## 디렉터리 구조

```
opsw-team/
├─ AGENTS.md              # AI 도구 공통 규칙 원본 (Codex가 읽음)
├─ CLAUDE.md              # @AGENTS.md (Claude Code가 읽음)
├─ CONTRIBUTING.md        # 팀원 작업 규칙
├─ requirements/          # 기능별 요구사항 OPSW-002 ~ 009 (Issue #2 ~ #9)
├─ spdd/
│  ├─ commands/           # SPDD 커맨드 6종 (spdd-analysis 등)
│  ├─ template/           # 분석 · REASONS Canvas · 테스트 시나리오 템플릿
│  ├─ analysis/           # 기능별 분석 문서
│  └─ prompt/             # 기능별 REASONS Canvas
├─ trace_schema/          # trace JSON 스키마 · 검증기 · 샘플 (Python ↔ 웹 계약)
├─ scenarios/             # LangGraph 시나리오 + trace 추출기 (OPSW-003에서 생성)
├─ web/                   # Vite + React 앱
│  ├─ src/panels/         # 대시보드 패널 4개 (그래프 · State · 코드 · 타임라인)
│  └─ public/traces/      # 추출된 trace JSON
├─ tests/                 # 레포 구조 검사
├─ docs/superpowers/      # 설계 문서(specs/), 구현 계획(plans/)
└─ .github/               # PR · Issue 템플릿, CI
```

## 프로젝트 셋업

처음 한 번만 하면 됩니다. 명령은 **Windows(PowerShell)** 기준이고, macOS/Linux 명령은 따로 적었습니다.

### 1. 필요한 프로그램 설치

| 프로그램 | 용도 | 확인 명령 → 기대 결과 |
|---|---|---|
| Git | 형상관리 | `git --version` → `git version 2.x` |
| VS Code | 편집기 | `code --version` → 버전 출력 |
| uv | Python 환경·패키지 관리 (Python도 자동 설치) | `uv --version` → `uv 0.x` |
| Node.js 24 | 웹 개발 | `node -v` → `v24.x` |
| GitHub CLI | PR·Issue 작업 (선택이지만 권장) | `gh --version` → `gh version 2.x` |
| Claude Code 또는 Codex | AI 개발 도구 (본인이 쓰는 것 하나) | `claude --version` 또는 `codex --version` → 버전 출력 |

**Windows (PowerShell)**

```powershell
winget install -e --id Git.Git
winget install -e --id Microsoft.VisualStudioCode
winget install -e --id astral-sh.uv
winget install -e --id OpenJS.NodeJS.24
winget install -e --id GitHub.cli
```

**macOS (Homebrew)**

```bash
brew install git uv node@24 gh
brew install --cask visual-studio-code
```

설치 후 **터미널을 새로 열어야** 명령을 찾을 수 있습니다.

Node는 CI와 같은 **24 버전**을 씁니다. "LTS" 패키지는 26 이상이 설치될 수 있으니 위의 24 전용 패키지를 쓰세요. Python은 따로 설치하지 않아도 됩니다. 아래 `uv sync`가 필요한 버전(3.11 이상)을 알아서 받아 옵니다.

**AI 도구 (본인이 쓰는 것만)**

```bash
# Claude Code
npm install -g @anthropic-ai/claude-code
claude            # 처음 실행 시 브라우저로 로그인

# Codex
npm install -g @openai/codex
codex             # 처음 실행 시 ChatGPT 계정으로 로그인
```

### 2. 레포 접근 권한과 GitHub 로그인

1. 비공개 레포입니다. 이메일이나 GitHub 알림으로 온 **collaborator 초대를 먼저 수락**합니다.
2. GitHub CLI로 로그인합니다. `git push`도 이 로그인을 사용합니다.

```bash
gh auth login     # GitHub.com → HTTPS → 브라우저로 로그인
gh auth status    # "Logged in to github.com" 이 보이면 성공
```

3. 커밋에 표시될 이름과 이메일을 설정합니다 (이미 했다면 건너뜀).

```bash
git config --global user.name "본인 이름"
git config --global user.email "GitHub에 등록된 이메일"
```

### 3. 레포 받기와 Python 환경

```bash
git clone https://github.com/noveeda/opsw-team.git
cd opsw-team
uv sync           # .venv 생성 + 의존성 설치
uv run pytest     # 마지막 줄이 "N passed"이고 failed가 없으면 성공
```

### 4. VS Code 설정

1. `code .`으로 레포 폴더를 엽니다.
2. 오른쪽 아래 **"권장 확장을 설치하시겠습니까?"** 알림에서 **모두 설치**를 누릅니다. 알림을 놓쳤다면 확장 탭에서 `@recommended`를 검색합니다.
3. `Ctrl+Shift+P` → **Python: Select Interpreter** → `.venv` 안의 Python을 고릅니다.

저장할 때 자동 포맷, UTF-8, LF 줄바꿈은 레포의 `.vscode/settings.json`, `.editorconfig`가 맞춰 줍니다. 따로 설정할 필요가 없습니다.

### 5. AI 도구가 팀 규칙을 읽는지 확인

레포 폴더에서 본인 도구로 아래 질문을 보냅니다. 두 도구 모두 `AGENTS.md`의 팀 규칙을 읽습니다.

```bash
claude -p "이 프로젝트에서 REASONS Canvas 파일은 어느 폴더에 저장해? 폴더 경로만 한 줄로 답해."
codex exec "이 프로젝트에서 REASONS Canvas 파일은 어느 폴더에 저장해? 폴더 경로만 한 줄로 답해."
```

답에 `spdd/prompt/`가 나오면 성공입니다. 다른 답이 나오면 레포 루트에서 실행했는지 확인하세요.

### 6. 웹 실행

레포 루트에서 실행합니다.

```bash
npm --prefix web install      # 처음 한 번, 그리고 web/package.json이 바뀌었을 때
npm --prefix web run dev      # 개발 서버 실행
```

터미널에 나온 주소(기본 `http://localhost:5173/opsw-team/`)를 브라우저로 엽니다. 상단 드롭다운에 `web/public/traces/`에 있는 시나리오가 나오면 성공입니다. 개발 서버는 `Ctrl+C`로 끕니다.

| 명령 | 하는 일 | 통과 기준 |
|---|---|---|
| `npm --prefix web test` | 웹 테스트 (Vitest) | 실패 0개 |
| `npm --prefix web run build` | 타입 검사 + 배포용 빌드 (`web/dist/`) | 오류 없이 끝남 |
| `npm --prefix web run lint` | ESLint | 오류 0개 |
| `npm --prefix web run format:check` | Prettier 포맷 검사 (`format`은 자동 수정) | "All matched files use Prettier code style!" |

### 셋업 확인 체크리스트

- [ ] `gh auth status` → `Logged in to github.com`
- [ ] `uv run pytest` → 마지막 줄이 `N passed`, `failed` 없음
- [ ] VS Code 확장 탭 `@recommended` → 모두 설치됨
- [ ] AI 도구에 위 질문 → `spdd/prompt/`
- [ ] `npm --prefix web install` 후 `npm --prefix web test` → 실패 0개

셋업이 끝나면 [CONTRIBUTING.md](CONTRIBUTING.md)를 읽고 자기 담당 Issue에서 시작합니다.
