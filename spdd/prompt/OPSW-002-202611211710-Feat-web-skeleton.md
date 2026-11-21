# OPSW-002 웹 앱 뼈대 — REASONS Canvas

- ID: OPSW-002
- 요구사항: `requirements/OPSW-002-web-skeleton.md`
- 분석: `spdd/analysis/OPSW-002-202611211700-Analysis-web-skeleton.md`
- 작성일: 2026-11-21
- 담당: A · noveeda (Claude Code)

> 이 Canvas는 손으로 직접 고치지 않는다. 바꿀 때는 `spdd-prompt-update`(요구사항 변경) 또는 `spdd-sync`(코드 쪽 변경)를 쓴다.

## R — Requirements

해결할 문제: OPSW-004(그래프·State 패널)와 OPSW-005(타임라인·코드 패널)가 동시에 개발할 수 있도록, trace를 불러와 시나리오를 고르고 대시보드 4영역의 자리를 보여주는 웹 앱 뼈대를 만든다.

| # | 인수 조건 (요구사항 원문) | 확인 방법 |
|---|---|---|
| R1 | `web/`에 Vite + React + TypeScript(strict) + Tailwind CSS 프로젝트가 있고 `npm --prefix web run build`가 성공한다 | `npm --prefix web run build` → 오류 없이 끝나고 `web/dist/index.html` 생성. `web/tsconfig.app.json`에 `"strict": true` |
| R2 | ESLint, Prettier, Vitest가 설정되어 있고 `npm --prefix web test`가 성공한다 | `npm --prefix web test` → 실패 0개. `npm --prefix web run lint` → 오류 0개. `npm --prefix web run format:check` → 통과 |
| R3 | `trace_schema/examples/s1.sample.json`을 `web/public/traces/s1.json`으로 복사해 사용한다 | 두 파일이 바이트 단위로 같음 (`git diff --no-index` 출력 없음). `uv run python -m trace_schema.validate web/public/traces/*.json` → 출력 없음 |
| R4 | `web/public/traces/`의 trace 목록을 읽어 상단 드롭다운에서 시나리오를 고를 수 있다 | `loadTraces.test.ts` (O3), `App.test.tsx`의 드롭다운 테스트 (O4) |
| R5 | 대시보드 4영역의 빈 자리가 배치되어 있다: 그래프(왼쪽, 넓게) / State(오른쪽) / 코드(아래) / 캡션 + 타임라인(맨 아래) | `App.test.tsx`의 4영역 테스트 (O4) + `npm --prefix web run dev`로 화면 확인 |
| R6 | trace용 TypeScript 타입이 `trace_schema/trace.schema.json`의 필드와 일치한다 | `trace.test.ts`의 키 목록 테스트 2개 (O2) + `TRACE_KEYS`·`STEP_KEYS`의 컴파일 검사. 샘플 값의 형식은 CI의 `trace_schema.validate`가 확인 |
| R7 | 선택한 시나리오의 `title`과 `concept`이 화면에 보인다 | `App.test.tsx`의 제목·개념 테스트 (O4) |

추가 완료 기준(분석에서 정함):

- R8: 시나리오를 바꾸면 현재 단계(`stepIndex`)가 0으로 돌아간다 → `App.test.tsx` (O4)
- R9: README "웹 실행" 절에 실행 방법이 있다 → O5

## E — Entities

trace 필드명은 `trace_schema/trace.schema.json`과 정확히 같다.

```
Trace
├─ id: string                      // "s1"
├─ title: string
├─ concept: string
├─ graph: { nodes: GraphNode[], edges: GraphEdge[] }
│    GraphNode { id: string, label: string }           // START/END id = "__start__" / "__end__"
│    GraphEdge { source: string, target: string, conditional: boolean, label: string | null }
├─ source: string                  // 시나리오 .py 전체
├─ nodeCode: Record<string, NodeCodeSpan>
│    NodeCodeSpan { startLine: number, endLine: number }
├─ initialState: Record<string, unknown>
└─ steps: Step[]
     Step { index: number, activeNodes: string[], caption: string,
            updates: Record<string, Record<string, unknown>>, state: Record<string, unknown> }
```

화면 상태 (모두 `App` 한 곳에서 관리):

- `traces: Trace[] | null` — `null`이면 불러오는 중
- `selectedId: string` — 고른 시나리오 id
- `stepIndex: number` — 현재 단계 (0부터)

## A — Approach

1. **trace 목록**: 코드 안 고정 목록 `SCENARIO_IDS = ["s1", "s2", "s3", "s4"]`. 각 id를 `${BASE_URL}traces/<id>.json`으로 불러오고, 응답 실패·JSON 파싱 실패(Vite 개발 서버가 없는 파일에 `index.html`을 주는 경우 포함)는 "아직 없음"으로 보고 건너뛴다. 결과는 `SCENARIO_IDS` 순서를 유지한다. 대안(목록 파일, Vite 플러그인)은 분석 문서 참고 — 목록 파일을 `public/traces/`에 두면 CI trace 검증이 실패하고, 플러그인은 과하다.
2. **패널 구조**: `App`이 상태를 갖고 4개 패널에 props로 내려준다. 이 기능에서 패널은 영역 이름과 간단한 안내 문구만 보여주는 자리 표시다. props는 OPSW-004·005와의 계약이므로 아래 Structure의 시그니처를 그대로 쓴다.
3. **타입 일치**: 타입은 손으로 쓴다. `Record<keyof Trace, true>` 형태의 키 목록 객체를 두어, 타입의 키가 하나라도 빠지거나 남으면 컴파일 오류가 나게 한다. 테스트는 그 키 목록과 스키마 `required` 목록이 같은지 확인한다(최상위·step 각각).
4. **프로젝트 생성**: `create-vite@9.3.4 --template react-ts --eslint`로 만들고(기본 린터가 oxlint라 `--eslint` 필요), 아래 Structure의 버전으로 맞춘다. 템플릿의 예제 코드(카운터, 로고)는 지운다.

## S — Structure

### 만들 파일

| 경로 | 내용 |
|---|---|
| `web/package.json`, `web/package-lock.json` | 스크립트: `dev`=`vite`, `build`=`tsc -b && vite build`, `test`=`vitest run`, `lint`=`eslint .`, `format`=`prettier --write .`, `format:check`=`prettier --check .`, `preview`=`vite preview` |
| `web/index.html` | `<html lang="ko">`, `<title>LangGraph 공유 State 시각화</title>` |
| `web/vite.config.ts` | 플러그인 `react()`, `tailwindcss()`. `test: { environment: "jsdom" }`. `base`는 설정하지 않음(OPSW-009 담당) |
| `web/tsconfig.json`, `web/tsconfig.app.json`, `web/tsconfig.node.json` | 템플릿 기준, `strict: true`, `resolveJsonModule: true`, `types`에 `vitest/globals` 불필요(명시적 import 사용) |
| `web/eslint.config.js` | `create-vite --eslint` 옵션이 만드는 flat config(js recommended, typescript-eslint recommended, react-hooks, react-refresh) + 마지막에 `eslint-config-prettier`. `dist` 무시. (create-vite 9.3.4 react-ts 템플릿의 기본 린터는 oxlint이므로 `--eslint`로 생성) |
| `web/.prettierrc.json` | `{}` (Prettier 기본값) |
| `web/.prettierignore` | `dist`, `node_modules`, `package-lock.json`, `public/traces` (trace JSON은 추출기 출력 그대로 둠) |
| `web/src/main.tsx` | `App` 렌더링, `index.css` import |
| `web/src/index.css` | `@import "tailwindcss";` |
| `web/src/trace.ts` | `Trace`, `GraphNode`, `GraphEdge`, `NodeCodeSpan`, `Step` 타입 + `TRACE_KEYS: Record<keyof Trace, true>`, `STEP_KEYS: Record<keyof Step, true>` |
| `web/src/trace.test.ts` | O2 테스트 |
| `web/src/loadTraces.ts` | `export const SCENARIO_IDS = ["s1", "s2", "s3", "s4"] as const;` `export async function loadTraces(fetchFn: typeof fetch = fetch, baseUrl: string = import.meta.env.BASE_URL): Promise<Trace[]>` |
| `web/src/loadTraces.test.ts` | O3 테스트 |
| `web/src/App.tsx` | 상태 3개(E 참고), 상단 바(드롭다운 + 제목·개념), 4영역 그리드 |
| `web/src/App.test.tsx` | O4 테스트 |
| `web/src/panels/GraphPanel.tsx` | `export function GraphPanel(props: { trace: Trace; stepIndex: number })` |
| `web/src/panels/StatePanel.tsx` | `export function StatePanel(props: { trace: Trace; stepIndex: number })` |
| `web/src/panels/CodePanel.tsx` | `export function CodePanel(props: { trace: Trace; stepIndex: number })` |
| `web/src/panels/TimelinePanel.tsx` | `export function TimelinePanel(props: { trace: Trace; stepIndex: number; onStepChange: (stepIndex: number) => void })` |
| `web/public/traces/s1.json` | `trace_schema/examples/s1.sample.json` 복사본 |

### 고칠 파일

| 경로 | 내용 |
|---|---|
| `README.md` | "6. 웹 실행" 절을 실제 명령으로 채움 (O5) |

### 화면 배치 (Tailwind 그리드, 데스크톱 기준)

```
┌──────────────────────────────────────────────────────────┐
│ [시나리오 ▾]  제목(title)  ·  개념(concept)               │  ← header
├────────────────────────────────────┬─────────────────────┤
│ 그래프 (region "그래프")  2/3 폭    │ State (region "State") │
├────────────────────────────────────┴─────────────────────┤
│ 코드 (region "코드")                                      │
├──────────────────────────────────────────────────────────┤
│ 캡션 + 타임라인 (region "타임라인")                        │
└──────────────────────────────────────────────────────────┘
```

각 패널의 최상위 요소는 `<section aria-label="그래프">`처럼 위 이름의 `aria-label`을 가진다(테스트와 접근성 공용).

### 새 의존성 (npm, 2026-11-21 기준)

| 패키지 | 버전 | 이유 |
|---|---|---|
| react, react-dom | ^19.3.1 | UI |
| vite | ^8.3.8 | 빌드·개발 서버 |
| @vitejs/plugin-react | ^6.3.0 | React 지원 |
| typescript | **~6.0.3** | 7.0은 typescript-eslint 8.73.0이 지원하지 않음(`<6.1.0`) |
| @types/react, @types/react-dom | ^19.3.0 | 타입 |
| tailwindcss, @tailwindcss/vite | ^4.3.5 | 스타일 |
| vitest | ^5.1.1 | 테스트 |
| jsdom | ^31.0.1 | 테스트용 DOM |
| @testing-library/react | ^16.3.3 | 컴포넌트 테스트 |
| @testing-library/dom | ^10.4.2 | @testing-library/react의 peer |
| eslint, @eslint/js | ^10.15.0, ^10.0.1 | 린트 |
| typescript-eslint | ^8.73.0 | TS 린트 |
| eslint-plugin-react-hooks, eslint-plugin-react-refresh | ^7.1.1, ^0.5.8 | React 린트 (템플릿 기본) |
| globals | ^17.14.0 | ESLint 환경 (템플릿 기본) |
| prettier | ^3.10.1 | 포맷 |
| eslint-config-prettier | ^10.1.8 | ESLint와 Prettier 충돌 방지 |

`create-vite` 템플릿이 넣는 다른 개발 의존성이 있으면 그대로 두되 위 버전 범위와 충돌하지 않게 한다. 위 표에 없는 런타임 의존성은 추가하지 않는다.

## O — Operations

1. **프로젝트 생성과 도구 설정** — `create-vite@9.3.4 react-ts`로 `web/` 생성, 예제 코드 제거, Structure의 버전·스크립트·설정 파일 적용, Tailwind 연결. 첫 테스트 `App.test.tsx`의 `renders page heading`: `App`을 렌더링하면 `<h1>`에 "LangGraph 공유 State 시각화"가 보인다(이 단계의 `App`은 제목만 있음, `loadTraces`는 아직 없음).
   - 완료 확인: `npm --prefix web test` → 1 passed / `npm --prefix web run build` → 성공 / `npm --prefix web run lint` → 오류 0 / `npm --prefix web run format:check` → 통과
2. **trace 타입과 샘플** — `web/src/trace.ts` 작성, `web/public/traces/s1.json` 복사. 테스트 `trace.test.ts`:
   - `trace keys match schema required`: `Object.keys(TRACE_KEYS).sort()`가 스키마 `required`를 정렬한 것과 같음
   - `step keys match schema required`: `Object.keys(STEP_KEYS).sort()`가 스키마 `properties.steps.items.required`를 정렬한 것과 같음
   - `sample trace is usable as Trace`: `s1.json`을 `?raw` 문자열로 불러와 `JSON.parse`한 값을 `Trace`로 받아 `id === "s1"`, `steps.length === 3`, `steps[0].activeNodes` 가 `["researcher"]`. (JSON 직접 import는 TypeScript가 배열 원소에 `writer?: undefined` 같은 필드를 추론해 `Trace`에 대입되지 않으므로 쓰지 않는다. 앱이 fetch로 받는 방식과 같다)
   - 스키마는 테스트에서만 `../../trace_schema/trace.schema.json`으로 import한다
   - 완료 확인: `npm --prefix web test` → 위 3개 포함 전부 통과 / `git diff --no-index trace_schema/examples/s1.sample.json web/public/traces/s1.json` → 출력 없음
3. **trace 불러오기** — `web/src/loadTraces.ts`. 테스트 `loadTraces.test.ts` (가짜 `fetchFn` 주입):
   - `loads traces in SCENARIO_IDS order`: s2, s1 순서로 응답이 와도 결과 id가 `["s1", "s2"]`
   - `skips missing traces`: s2~s4가 HTTP 404면 결과 id가 `["s1"]`
   - `skips html fallback`: s2가 200 + `<!doctype html>` 본문이면 건너뜀
   - `uses base url`: `baseUrl = "/opsw-team/"`이면 `"/opsw-team/traces/s1.json"`을 요청
   - `returns empty when nothing loads`: 모두 실패하면 `[]`
   - 완료 확인: `npm --prefix web test` → 위 5개 포함 전부 통과
4. **대시보드와 시나리오 선택** — `App.tsx`와 패널 4개. 패널은 `aria-label` 영역 + 영역 이름 + "OPSW-00N에서 구현" 안내 문구 + props에서 계산한 요약 한 줄(예: GraphPanel "노드 N개 · 단계 N", TimelinePanel "단계 N / M"). 요약 줄은 받은 props를 실제로 써서 `noUnusedParameters`·no-unused-vars 오류를 피하기 위한 것이며, 각 패널 담당 기능에서 교체한다. `App`은 마운트 시 `loadTraces()`를 부르고, 불러오는 동안 "시나리오를 불러오는 중…", 결과가 비면 "불러온 시나리오가 없습니다. web/public/traces/를 확인하세요."를 보여준다. 첫 시나리오를 기본 선택. 테스트 `App.test.tsx` (`loadTraces`는 `vi.mock`으로 두 개의 가짜 trace를 돌려줌):
   - `shows four dashboard regions`: `getByRole("region", { name })`로 "그래프", "State", "코드", "타임라인"이 모두 있음
   - `lists scenarios in dropdown`: `combobox`("시나리오")의 옵션 텍스트가 두 trace의 `title` 순서와 같음
   - `shows title and concept of selected scenario`: 처음엔 첫 trace의 title·concept, 두 번째를 고르면 두 번째의 title·concept
   - `resets step to 0 on scenario change`: `TimelinePanel`을 `vi.mock`으로 바꿔 `onStepChange(2)`를 호출하게 한 뒤 시나리오를 바꾸면 `TimelinePanel`이 받은 `stepIndex`가 0
   - `shows empty message when no traces`: `loadTraces`가 `[]`면 빈 목록 안내 문구
   - 완료 확인: `npm --prefix web test` → 위 5개 포함 전부 통과 / `npm --prefix web run dev` 후 브라우저에서 4영역 배치가 위 그림과 같음
5. **문서와 최종 검증** — README "6. 웹 실행" 절을 채움: `npm --prefix web install`(처음 한 번), `npm --prefix web run dev` → 터미널에 나온 주소(기본 `http://localhost:5173/`) 열기, `npm --prefix web test`, `npm --prefix web run build`.
   - 완료 확인: `uv run pytest` → failed 없음 / `uv run python -m trace_schema.validate web/public/traces/*.json` → 출력 없음 / `npm --prefix web test` → 실패 0 / `npm --prefix web run build` → 성공 / `npm --prefix web run lint` → 오류 0 / `npm --prefix web run format:check` → 통과

## N — Norms

`AGENTS.md`의 코딩 규칙(5절)을 따른다. 이 기능에만 추가로 적용할 규칙:

- UI 문구(제목, 영역 이름, 안내 문구)는 한국어. 영역 이름은 Structure 그림의 "그래프", "State", "코드", "타임라인"을 그대로 쓴다.
- 테스트에서 요소는 역할·이름(`getByRole`)으로 찾는다. `data-testid`는 쓰지 않는다.
- 패널 컴포넌트는 named export(`export function GraphPanel`), 파일 하나에 컴포넌트 하나.
- import 경로는 상대 경로. 별칭(`@/`)을 만들지 않는다.

## S — Safeguards

`AGENTS.md`의 절대 규칙(2절)을 따른다. 이 기능에서 절대 어기면 안 되는 제약:

- trace는 항상 `import.meta.env.BASE_URL` 기준 주소로 불러온다. `/traces/...` 같은 절대 경로 금지 (OPSW-009 배포 경로 변경 대비).
- `web/public/traces/`에는 trace JSON만 둔다 (CI가 이 폴더의 모든 .json을 trace로 검증).
- 앱 코드(`*.test.*`가 아닌 파일)는 `trace_schema/`나 레포의 다른 폴더를 import하지 않는다. 스키마 import는 테스트에서만 허용.
- 패널 props 시그니처는 Structure 그대로. OPSW-004·005가 이 계약으로 개발한다.
- React Flow, dagre, prism-react-renderer는 설치하지 않는다 (OPSW-004·005 범위).
- `typescript`는 `~6.0.3`에서 올리지 않는다.
- Vite `base`를 설정하지 않는다 (OPSW-009 범위).

## 변경 이력

- 2026-11-21 최초 작성
- 2026-11-21 sync: O2 샘플 테스트를 `?raw` + `JSON.parse` 방식으로, R6 확인 방법 정정 / O4 패널 자리 표시에 props 요약 줄 추가 / ESLint 설정은 `create-vite --eslint`로 생성(템플릿 기본은 oxlint)
