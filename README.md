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
├─ web/                   # Vite + React 앱 (OPSW-002에서 생성)
│  └─ public/traces/      # 추출된 trace JSON
├─ tests/                 # 레포 구조 검사
├─ docs/superpowers/      # 설계 문서(specs/), 구현 계획(plans/)
└─ .github/               # PR · Issue 템플릿, CI
```

## 시작하기

```bash
uv sync           # Python 환경 (Python 3.11 이상, uv 필요)
uv run pytest     # 테스트
```

웹 실행 방법은 OPSW-002(웹 앱 뼈대) 완료 후 추가합니다.
