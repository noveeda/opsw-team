# LangGraph 공유 State 시각화 데모 — 설계 문서

- 작성일: 2026-11-19
- 상태: 승인됨 (2026-11-19). 2026-11-21 정정: 팀 AI 도구는 Claude Code와 Codex 두 가지 (Gemini CLI 제외)
- 표기: **[결정]** = 사용자가 대화에서 정한 것, **[제안]** = 설계자(Claude)가 정한 것으로 팀이 바꿀 수 있음

---

## 1. 의도와 이유

오픈소스SW 수업 팀 과제(3인, 1주)로 만드는 **교육용 데모 웹사이트**다.

LangGraph/LangChain으로 연결된 여러 에이전트가 협업하는 흐름을 **노드-엣지 다이어그램 위에서 단계별·시간순으로 재생**해 보여준다. 핵심은 **공유 State**다. 에이전트들은 서로 직접 대화하지 않고, 그래프 바깥의 공용 state를 읽고 써서 이어진다. 이 사실이 화면에서 바로 보이게 하는 것이 목적이다. [결정]

**성공 기준** [결정]
발표자 설명 없이 **사이트만 혼자 본 사람**이 다음을 설명할 수 있으면 성공이다. [결정: 혼자서 이해하는 방식]
1. LangGraph 그래프에서 에이전트(노드)들이 어떤 순서·조건으로 협업하는지
2. 각 노드가 공유 State에서 무엇을 읽고, state의 **일부만** 반환해 갱신한다는 것 (쓰기는 State 패널의 초록 강조로, 읽기는 코드 패널과 캡션으로 전달 — 읽기를 별도 추적·표시하지 않음 [결정])
3. (시나리오 진행에 따라) 조건부 라우팅, 병렬 실행과 reducer, 순환과 종료 조건

부차 목적(과제 요건) [결정]
- 오픈소스 5개 이상 사용
- VS Code + Git으로 형상관리·협업
- 팀원 3명이 **서로 다른 AI 도구**(Claude Code, Codex)를 써도 일관된 결과물이 나오도록 **SPDD(Structured-Prompt-Driven Development)** 로 개발

## 2. 목표 / 비목표 / 반목표

**목표**
- 시나리오 4개를 다이어그램 + State 패널 + 코드 패널 + 타임라인으로 재생
- 화면의 state 변화와 코드는 **실제 LangGraph 실행 결과**에서 나온 것
- 정적 사이트로 배포해 URL 하나로 시연 가능

**비목표** (하지 않음)
- 실제 LLM 호출, API 키 사용 [결정: 데모가 목적]
- 실시간 백엔드 서버 [결정: 접근 3 제외]
- 브라우저에서 그래프를 편집하거나 사용자 입력으로 새 실행을 만드는 기능
- LangGraph Store(장기 메모리), interrupt(사람 개입), LangSmith 연동 [결정: Store 제외]
- 모바일 최적화 — 데스크톱/발표 화면 우선 [제안]

**반목표** (기술적으로 돌아가도 이러면 실패)
- 화면이 보여주는 state 변화가 실제 LangGraph 동작과 다름 (틀린 걸 가르침)
- 사이트를 띄우는 데 서버, API 키, Python이 필요함
- 세 사람의 AI 도구가 서로 다른 스타일·구조로 코드를 만들어 한 사람이 만든 것처럼 보이지 않음
- 1주 안에 끝나지 않음

## 3. 제약

- 기간 1주(7일), 인원 3명 [결정]
- 오픈소스 5개 이상 [결정]
- VS Code + Git(GitHub) [결정]
- AI 도구: Claude Code, Codex 두 가지 [결정, 2026-11-21 정정]
- 개발 방법론: SPDD [결정]

## 4. 접근 방식 (Approaches)

화면(React + React Flow)은 세 방식이 같고, **시나리오 데이터를 어디서 얻느냐**가 다르다.

| # | 방식 | 장점 | 단점 |
|---|---|---|---|
| 1 | 시나리오 JSON 직접 작성 | 가장 단순, 웹만으로 끝남 | 실제 LangGraph 동작과 어긋나도 알 수 없음 → 반목표 위반 위험 |
| **2** | **실제 LangGraph 스크립트를 가짜 LLM으로 실행 → 기록(trace) JSON 추출 → 웹이 재생** | 보여주는 state·코드가 진짜 실행 결과. LangGraph/LangChain이 자연스럽게 사용 오픈소스에 포함. 시나리오 단위로 일을 나누기 쉬움 | 팀원 모두 Python 환경 필요(단, trace 재생성 때만) |
| 3 | FastAPI + LangGraph 실시간 스트리밍 | 진짜 라이브 | 서버 배포 필요, 1주에 과함, 시연 중 장애 위험 |

**선택: 2번** [결정]. 이유: 성공 기준이 "LangGraph 공유 State를 정확히 이해시키기"라서, 보여주는 내용의 정확성 보장이 Python 단계 하나의 비용보다 크다.

## 5. 결정된 내용

### 5.1 시나리오 4개 [결정]

순서대로 보면 커리큘럼이 되도록, 시나리오마다 새 개념 하나를 도입한다.

| # | 목표 | 에이전트 구성 | 새로 보여줄 개념 |
|---|---|---|---|
| 1 | 블로그 글 작성 | 리서처 → 작가 → 검토자 (순차) | StateGraph, 노드, 엣지, 노드가 state 일부만 반환 |
| 2 | 고객 문의 처리 | 분류(슈퍼바이저) → 환불 / 기술지원 / 일반 중 하나 | 조건부 엣지, 라우팅 |
| 3 | 여행 계획 | 항공·숙소·맛집 병렬 → 취합 | 병렬 실행, reducer |
| 4 | 코드 작성·리뷰 | 작성자 ↔ 비평가, 통과까지 반복 | 순환, 종료 조건, state 안의 반복 횟수 |

일정이 밀리면 4번을 먼저 뺀다(1~3만으로 핵심 전달 가능). [제안, 대화에서 이의 없음]

시나리오 2는 분류 노드가 한 번 라우팅하고 끝나는 구조로 만든다(슈퍼바이저로 되돌아오는 루프 없음). 순환 개념은 시나리오 4에서 처음 등장해야 하기 때문이다. [제안, 빌더 점검 반영]

### 5.2 화면: A 대시보드형 [결정]

```
┌──────────────────────────────────────────────────────────┐
│ [시나리오 ▾ 1. 블로그 글 작성]                 2 / 4 단계 │
├────────────────────────────────────┬─────────────────────┤
│ 그래프 다이어그램 (넓게)           │ 공유 State           │
│                                    │ topic: "…"           │
│ START → 리서처 → [작가] → 검토자 → END │ notes: [3개]     │
│        (완료=흐리게, 실행중=강조색)  │ + draft: "…" (초록) │
├────────────────────────────────────┴─────────────────────┤
│ 코드: 지금 실행 중인 노드 함수 (해당 줄 강조)            │
├──────────────────────────────────────────────────────────┤
│ 💬 작가는 리서처가 state에 남긴 notes를 읽어 draft를 씀  │
│ ⏮ ◀ ▶ ⏭  ━━━━━━━●──────────  0.5x 1x 2x                │
└──────────────────────────────────────────────────────────┘
```

- 실행 중 노드 = 강조색, 완료 노드 = 흐리게, 미실행 = 기본 [결정]
- State 패널: 이번 단계에서 추가·변경된 필드를 초록색으로 강조 [결정]
- 타임라인을 뒤로 이동하면 그 시점의 state 스냅샷이 보임 → 체크포인터 개념을 자연스럽게 노출 [결정]
- 별도 해설 패널은 두지 않는다. "강조 노드 → 초록 state 변경분"으로 시선을 유도 [결정]
- 대신 타임라인 바로 위에 **단계별 한 줄 캡션**을 둔다. 사이트만 보고도 이해되어야 하기 때문이다. 캡션은 그 단계에서 무엇을 읽고 무엇을 썼는지, 왜 그쪽으로 갔는지를 한 문장으로 말한다. [결정: 혼자서 이해 / 형태는 제안]
- 시나리오를 처음 열면 `concept` 한 줄(이 시나리오에서 배울 개념)을 다이어그램 위에 보여준다. [제안]

### 5.3 SPDD를 두 AI 도구(Claude Code, Codex)에서 공통으로 쓰기 [결정: SPDD 사용 / 구조는 제안]

SPDD 원문: Thoughtworks, "Structured-Prompt-Driven Development (SPDD)", https://martinfowler.com/articles/structured-prompt-driven/

원칙: **규칙과 프롬프트의 원본은 한 곳**에 두고, 각 도구는 그 원본을 읽게만 한다.

| 파일 | 역할 | 읽는 도구 |
|---|---|---|
| `AGENTS.md` | 공통 규칙 원본(기술 스택, 폴더 구조, 코딩 규칙, SPDD 절차, 커맨드 호출 규칙) | Codex(기본), Claude(import) |
| `CLAUDE.md` | 한 줄 `@AGENTS.md` | Claude Code |
| `spdd/commands/spdd-*.md` | SPDD 커맨드 프롬프트 원본(평범한 마크다운) | 모든 도구 |

**커맨드 호출 규칙**(AGENTS.md에 명시): 사용자가 `spdd-analysis <대상>`처럼 말하면 AI는 `spdd/commands/spdd-analysis.md`를 읽고 그 지시를 따른다. 어떤 도구에서든 같은 문장으로 동작한다.

도구별 네이티브 단축 명령(Claude `.claude/commands/`, Codex `.agents/skills/`)은 원본을 가리키는 얇은 래퍼로만 둔다. 만들지 여부는 빌더 재량이다(§6).

**SPDD 커맨드 (이 프로젝트에 맞게 조정)** [제안]

| 커맨드 | 입력 → 출력 | 비고 |
|---|---|---|
| `spdd-analysis` | 요구사항(`requirements/`) + 코드 → `spdd/analysis/` 분석 문서 | 핵심 |
| `spdd-reasons-canvas` | 분석 → `spdd/prompt/` REASONS Canvas | 핵심 |
| `spdd-generate` | Canvas → 코드 + 테스트, Operations 순서대로 | 핵심. 원 글의 api-test 대신 테스트 작성 포함(이 프로젝트엔 API가 없음) |
| `spdd-prompt-update` | 요구사항 변경 → Canvas 갱신 → 재생성 | 핵심 |
| `spdd-sync` | 리팩터링 등 코드 변경 → Canvas에 반영 | 핵심 |
| `spdd-code-review` | Canvas + diff → 의도와 어긋난 부분 지적 | PR 리뷰 때 사용 |

`spdd-story`는 쓰지 않는다. 기능이 이미 이 문서 크기로 쪼개져 있다.

**SPDD 운영 규칙** (원 글 기준)
- Canvas는 손으로 직접 고치지 않는다. AI 대화를 통해서만 고친다.
- 로직을 수정할 때는 Canvas를 먼저 고치고 `spdd-generate`를 실행한다.
- 리팩터링은 코드를 먼저 고치고 `spdd-sync`를 실행한다.
- **PR 하나 = Canvas 하나 + 그 Canvas로 만든 코드**. 리뷰어는 "버그 찾기"보다 "Canvas 의도대로 됐는지"를 본다.
- 파일 이름: `<ID>-<YYYYMMDDHHmm>-<Type>-<이름>.md` (예: `OPSW-003-202611201030-Feat-state-panel.md`), Type ∈ Analysis / Feat / Test / Fix

### 5.4 형상관리·협업 (VS Code + Git) [제안]

**채점 기준** [결정]: 오픈소스 5개 이상 사용 여부, 협업이 어떻게 이뤄졌는지. AI 도구 사용 자체는 채점 대상이 아니다.
→ 협업 과정이 GitHub에 그대로 남도록 한다. SPDD는 채점용이 아니라 **AI 도구 간 일관성을 위한 팀 내부 방식**이므로, 기능 코드만 Canvas + PR을 거치고 레포 세팅·CI·설정 파일은 일반 PR로 처리한다.

- 기능마다 GitHub Issue 1개 → 브랜치 → PR(Issue 연결, Canvas 링크) → 팀원 리뷰 → 머지. 보고서에서 이 기록을 협업 근거로 쓴다.
- GitHub 원격 레포 1개, `main`은 항상 빌드되는 상태로 유지
- 기능 브랜치 `feat/OPSW-003-state-panel`, PR로만 `main`에 머지, 다른 팀원 1명 승인 필수
- 커밋 메시지: Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`)
- VS Code 공용 설정: `.vscode/extensions.json`(권장 확장), `.vscode/settings.json`(저장 시 포맷), `.editorconfig`
- GitHub Actions CI: PR마다 웹 빌드·테스트, Python trace 테스트 실행
- GitHub Pages 자동 배포 (main 머지 시)

## 6. 기술 구성 [제안 — 사용자가 "어떻게"를 위임함]

### 6.1 사용 오픈소스 (요건: 5개 이상)

| 영역 | 오픈소스 | 용도 |
|---|---|---|
| 시나리오 실행 | **LangGraph** | 시나리오 그래프 정의·실행, state 스냅샷 |
| 시나리오 실행 | **LangChain (langchain-core)** | 가짜 채팅 모델(`GenericFakeChatModel` 등)로 정해진 응답 반환 |
| 웹 | **React** + **TypeScript** | UI |
| 웹 | **Vite** | 빌드·개발 서버 |
| 웹 | **React Flow (@xyflow/react)** | 노드-엣지 다이어그램 |
| 웹 | **dagre (@dagrejs/dagre)** | 다이어그램 자동 배치 |
| 웹 | **Tailwind CSS** | 스타일 |
| 웹 | **prism-react-renderer** | 코드 패널 구문 강조 |
| 테스트 | **Vitest**, **pytest** | 웹 / trace 추출 테스트 |

→ 10개 이상. 보고서에는 각 오픈소스의 라이선스와 용도를 표로 정리한다.

### 6.2 폴더 구조

```
opsw-team/
├─ AGENTS.md / CLAUDE.md
├─ requirements/              # 기능별 요구사항(유저 스토리 + 인수 조건)
├─ spdd/
│  ├─ commands/               # spdd-*.md 커맨드 원본
│  ├─ template/               # REASONS Canvas, 분석 문서, 테스트 시나리오 템플릿
│  ├─ analysis/
│  └─ prompt/                 # REASONS Canvas
├─ scenarios/                 # Python: LangGraph 시나리오 + trace 추출
│  ├─ s1_blog.py … s4_code_review.py
│  ├─ export_trace.py         # 공통 추출기
│  └─ tests/
├─ web/                       # Vite + React 앱
│  └─ public/traces/s1.json … # 추출된 trace (커밋함)
└─ docs/
```

### 6.3 Trace JSON — Python과 웹 사이의 약속

두 언어를 잇는 **유일한 인터페이스**다. 1일차에 확정하고, 이후 바꿀 때는 Canvas를 거친다.

```jsonc
{
  "id": "s1",
  "title": "블로그 글 작성",
  "concept": "StateGraph, 노드, 엣지, 부분 갱신",
  "graph": {
    "nodes": [{ "id": "researcher", "label": "리서처" }],      // START/END 포함
    "edges": [{ "source": "researcher", "target": "writer", "conditional": false, "label": null }] // 조건부 엣지는 label에 분기 조건
  },
  "source": "…시나리오 .py 전체 소스…",
  "nodeCode": { "writer": { "startLine": 31, "endLine": 38 } }, // 노드 함수 위치
  "steps": [
    {
      "index": 0,
      "activeNodes": ["writer"],            // 병렬이면 여러 개
      "caption": "작가는 리서처가 남긴 notes를 읽어 draft를 씁니다.", // 단계별 한 줄 해설
      "updates": { "writer": { "draft": "LangGraph는…" } }, // 노드별로 이번 단계에 반환한 값
      "state": { "topic": "…", "notes": ["…"], "draft": "LangGraph는…" } // 단계 후 전체 state
    }
  ]
}
```

- **타임라인 한 칸 = LangGraph 슈퍼스텝 하나.** 병렬 노드는 같은 칸에서 함께 강조된다(시나리오 3). 엣지로 직접 이어진 두 노드는 같은 칸에 있을 수 없다(검증기가 검사).
- 아무것도 반환하지 않은 노드의 `updates` 값은 `{}`로 정규화한다(LangGraph는 `None`을 준다).
- `updates`(노드별로 반환한 것)와 `state`(reducer 적용 후)를 **둘 다** 저장한다. 시나리오 3에서 "각 노드가 반환한 값 ≠ 합쳐진 결과"를 보여주기 위해서다. 병렬 노드 여럿이 한 칸에 있으므로 `updates`는 노드 id로 나눈다. [제안, 빌더 점검 반영]
- 그래프 구조는 손으로 쓰지 않고 컴파일된 그래프에서 추출한다(`graph.get_graph()`). 노드 좌표는 웹에서 dagre로 계산한다.
- state 스냅샷은 체크포인터(`InMemorySaver`) + `get_state_history` 또는 `stream_mode` 기록에서 만든다. 어느 쪽을 쓸지는 빌더 재량.
- `caption`은 사람이 쓰는 유일한 내용이다. 시나리오 `.py` 안에 단계별 문장 목록으로 두고 추출기가 붙인다. 캡션 개수가 실제 단계 수와 다르면 pytest가 실패하게 해서, 실행 결과와 해설이 어긋나는 것을 막는다. [제안]
- trace JSON은 결정적이어야 한다(가짜 LLM, 고정 입력). 같은 스크립트를 다시 실행하면 같은 JSON이 나와야 한다 → pytest로 검증.

### 6.4 코딩 규칙 (AGENTS.md의 Norms 기본값)

- UI 문구는 한국어, 식별자·파일명은 영어
- TypeScript strict, 함수형 컴포넌트, 전역 상태 라이브러리는 쓰지 않음(재생 상태는 상위 컴포넌트 하나에서 관리)
- 웹은 `public/traces/*.json`만 읽는다. Python 결과물에 직접 의존하지 않는다.
- 새 의존성 추가는 Canvas의 Structure에 적고 PR에서 승인받는다.

## 7. 1주 일정과 역할 [제안]

팀원 배정 (2026-11-21 확정, 저장소 협업자 기준):

- **A** = @noveeda (Claude Code)
- **B** = @leesoochan85 (Codex)
- **C** = @Joo0201 (Claude Code 또는 Codex)

| 일차 | A | B | C |
|---|---|---|---|
| 1 | 레포 세팅(OPSW-001, 완료), **trace JSON 스키마 확정** (세 명 함께 리뷰), 웹 앱 뼈대 분석·Canvas (OPSW-002) | Python 환경, trace 추출기 분석·Canvas (OPSW-003) | 그래프 뷰·State 패널 분석·Canvas (OPSW-004) |
| 1–2 | 웹 앱 뼈대 (OPSW-002) | ↓ | ↓ |
| 2–3 | 타임라인 + 재생 상태 + 코드 패널 (OPSW-005) | trace 추출기 + 시나리오 1 (OPSW-003) | 그래프 뷰(React Flow + dagre) + State 패널(diff 강조) (OPSW-004) |
| 4–5 | 시나리오 4 — 루프 (OPSW-008) | 시나리오 3 — 병렬·reducer (OPSW-007) | 시나리오 2 — 라우팅 (OPSW-006) |
| 6 | 통합, GitHub Pages 배포 (OPSW-009) | 교차 리뷰(`spdd-code-review`), 버그 수정 | 교차 리뷰, 버그 수정 |
| 7 | 보고서·발표 자료(사용 오픈소스, SPDD 과정, AI 도구 협업 방식) | ← 함께 | ← 함께 |

- 1일차 스키마 확정 전에는 웹과 Python이 각자 진행하지 못한다. 그래서 스키마를 **가장 먼저** 정한다.
- 2–3일차에 웹은 손으로 만든 임시 `s1.json`으로 먼저 개발하고, 추출기가 나오면 교체한다.

## 8. 빌더에게 맡기는 것

- 각 시나리오의 구체적 state 필드, 가짜 LLM 응답 문구, 노드 이름(한국어 라벨)
- 시나리오 2에서 어떤 분기를 탈지(한 실행에서 경로 하나만 보여줌), 시나리오 4의 반복 횟수(2~3회 권장)
- 체크포인터와 stream 중 어느 쪽으로 스냅샷을 만들지
- 도구별 네이티브 래퍼 커맨드를 만들지 여부
- 색상, 애니메이션 세부, 재생 속도 기본값
- 패키지 관리 도구(npm/pnpm, pip/uv) 선택
- 테스트 범위 세부

## 9. 미해결

- 없음 (빌더 점검 질문 3건은 2026-11-19 사용자 답변으로 반영 완료)
