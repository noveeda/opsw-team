# OPSW-002 웹 앱 뼈대 — 분석

- ID: OPSW-002
- 요구사항: `requirements/OPSW-002-web-skeleton.md`
- 작성일: 2026-11-21

## 요구사항 요약

`web/`에 Vite + React + TypeScript(strict) + Tailwind CSS 앱을 만들고, ESLint·Prettier·Vitest를 갖춘다(`npm --prefix web run build`, `npm --prefix web test` 성공). 샘플 trace를 `web/public/traces/s1.json`으로 복사해 쓰고, trace 목록에서 시나리오를 드롭다운으로 고르면 그 시나리오의 `title`·`concept`이 보인다. 화면에는 대시보드 4영역(그래프·State·코드·캡션+타임라인)의 빈 자리가 있다. trace TypeScript 타입은 `trace_schema/trace.schema.json`과 일치해야 한다. 인수 조건은 7개다.

이 기능의 진짜 목적은 **OPSW-004(그래프·State 패널, C)와 OPSW-005(타임라인·코드 패널, A)가 동시에 개발할 수 있는 공통 틀**을 먼저 깔아 두는 것이다. 따라서 각 영역 컴포넌트의 이름·위치·props를 이 기능에서 정해 두는 것이 핵심이다.

## 도메인 개념

- **trace**: 시나리오 한 개의 실행 기록 JSON. 필드는 `id`, `title`, `concept`, `graph{nodes, edges}`, `source`, `nodeCode`, `initialState`, `steps[]` (`trace.schema.json`, 최상위 `additionalProperties: false`).
- **step**: 타임라인 한 칸 = LangGraph 슈퍼스텝 하나. `index`, `activeNodes[]`, `caption`, `updates{nodeId: object}`, `state`.
- **현재 단계(stepIndex)**: 재생 상태의 핵심 값. AGENTS.md 5절에 따라 **상위 컴포넌트 하나**(App)가 관리하고, 각 패널에는 props로 내려준다. 전역 상태 라이브러리는 쓰지 않는다.
- **Vite `public/` 폴더**: 빌드 없이 그대로 복사되는 정적 파일. 브라우저는 폴더 목록을 볼 수 없으므로, "어떤 trace가 있는지"는 따로 알려줘야 한다.
- **`import.meta.env.BASE_URL`**: Vite `base` 설정값. OPSW-009에서 `base`를 `/opsw-team/`으로 바꾸므로, trace를 불러오는 주소는 처음부터 이 값을 앞에 붙여야 한다.
- **SPA fallback**: Vite 개발 서버는 없는 경로에 `index.html`(HTTP 200)을 돌려준다. 없는 trace를 요청해도 404가 아니라 HTML이 오므로, "응답 상태"만으로 존재 여부를 판단하면 안 되고 JSON 파싱 실패도 "없음"으로 처리해야 한다.

## 관련 기존 코드

| 경로 | 관련 내용 |
|---|---|
| `trace_schema/trace.schema.json` | TypeScript 타입이 일치해야 하는 형식 원본. 필드 8개 + steps 항목 5개, 모두 필수 |
| `trace_schema/examples/s1.sample.json` | `web/public/traces/s1.json`으로 복사할 샘플 (OPSW-003이 진짜 결과로 교체) |
| `.github/workflows/ci.yml` | `web` job: `web/package.json`이 생기면 `npm ci` → `npm test` → `npm run build` 실행. `npm ci`는 **`web/package-lock.json` 커밋 필수**. `npm test`는 감시 모드가 아니라 한 번 실행하고 끝나야 함 |
| `.github/workflows/ci.yml` (python job) | `web/public/traces/*.json`이 생기면 **그 폴더의 모든 .json을 trace로 검증**함 → 이 폴더에 trace가 아닌 JSON(목록 파일 등)을 두면 CI 실패 |
| `.vscode/settings.json`, `.vscode/extensions.json` | Prettier(ts/tsx/json 기본 포매터), ESLint, Tailwind 확장 이미 권장됨 → 웹 프로젝트에 Prettier·ESLint 설정 파일이 있어야 저장 시 포맷이 동작 |
| `.editorconfig`, `.gitattributes` | 2칸 들여쓰기, LF, UTF-8 |
| `requirements/OPSW-004-graph-and-state-panel.md` | 이 뼈대 위에 그래프·State 패널을 얹음. "현재 단계 번호를 받아 그리는 컴포넌트" |
| `requirements/OPSW-005-timeline-playback-code.md` | 재생 상태를 상위 컴포넌트 하나에서 관리. "시나리오를 바꾸면 0단계로" |
| `requirements/OPSW-009-pages-deploy.md` | Vite `base` = `/opsw-team/` |

`web/` 폴더는 아직 없다.

## 위험 요소

1. **TypeScript 최신판(7.0)과 린트 도구 비호환**: 현재 npm 최신 `typescript`는 7.0.2인데, `typescript-eslint` 8.73.0은 `typescript >=4.8.4 <6.1.0`만 지원한다. 그대로 설치하면 ESLint가 동작하지 않거나 경고를 낸다 → **TypeScript는 6.0.x로 고정**해야 한다.
2. **trace 목록 파일과 CI 검증 충돌**: 목록 파일을 `web/public/traces/index.json`처럼 trace 폴더 안에 두면 CI python job이 그것을 trace로 검증해 실패한다.
3. **배포 경로**: trace를 `/traces/s1.json`처럼 절대 경로로 부르면 OPSW-009에서 `base`를 바꿀 때 전부 깨진다.
4. **병렬 개발 충돌**: 패널 컴포넌트의 파일 위치·props를 지금 정하지 않으면 OPSW-004(C)와 OPSW-005(A)가 각자 다른 구조로 만들어 머지할 때 충돌한다.
5. **타입과 스키마 어긋남**: TS 타입을 손으로 쓰면 스키마가 바뀔 때 조용히 어긋날 수 있다.
6. **Vitest 감시 모드**: `"test": "vitest"`로 두면 로컬에서 끝나지 않는다(CI에서는 자동으로 한 번 실행되지만 팀원이 PR 전 검증 명령을 돌릴 때 멈춘 것처럼 보임) → `vitest run`.
7. **일정**: 1~2일차. OPSW-004·005가 이 기능을 기다리므로 범위를 넓히지 않는다(각 패널의 실제 기능은 만들지 않음).

## 설계 방향

### (1) trace 목록을 아는 방법

| 후보 | 장점 | 단점 |
|---|---|---|
| A. 목록 파일 `web/public/scenarios.json` (trace 폴더 밖) | 시나리오 추가 시 코드 수정 없음 | 목록을 누가 갱신하는지 정해야 함(OPSW-003 추출기와 조율 필요), 갱신을 잊기 쉬움 |
| B. Vite 플러그인이 빌드·개발 시 `public/traces/`를 읽어 목록 자동 생성 | 수동 갱신 없음 | 설정 코드가 늘고 팀원이 이해하기 어려움, 개발 서버에서 파일 추가 감지 처리 필요 |
| **C. 코드 안의 고정 목록 `SCENARIO_IDS = ["s1", "s2", "s3", "s4"]`, 있는 것만 불러오기** | 가장 단순. 시나리오 개수가 설계상 4개로 고정. 아직 없는 trace(s2~s4)는 건너뛰므로 다른 팀원이 trace 파일만 추가하면 바로 드롭다운에 나타남 | 5번째 시나리오가 생기면 목록 한 줄 수정 필요 |

추천: **C**. 시나리오 수가 설계에서 고정돼 있고, 다른 팀원과 조율할 것이 없다. 불러오기는 `BASE_URL + "traces/<id>.json"`으로 하고, 응답 실패·JSON 파싱 실패는 "아직 없음"으로 보고 건너뛴다(SPA fallback 대비). 모두 불러오지 못하면 한국어 안내 문구를 보여준다.

### (2) 패널 구조 (병렬 개발용 계약)

`web/src/App.tsx`가 `traces`, 선택한 시나리오, `stepIndex`를 가지고, 아래 컴포넌트에 props로 내려준다. 이 기능에서는 각 컴포넌트를 **이름·위치·props만 정한 빈 자리**로 만든다.

| 컴포넌트 (파일) | props | 실제 구현 |
|---|---|---|
| `GraphPanel` (`web/src/panels/GraphPanel.tsx`) | `trace: Trace`, `stepIndex: number` | OPSW-004 |
| `StatePanel` (`web/src/panels/StatePanel.tsx`) | `trace: Trace`, `stepIndex: number` | OPSW-004 |
| `CodePanel` (`web/src/panels/CodePanel.tsx`) | `trace: Trace`, `stepIndex: number` | OPSW-005 |
| `TimelinePanel` (`web/src/panels/TimelinePanel.tsx`) | `trace: Trace`, `stepIndex: number`, `onStepChange: (i: number) => void` | OPSW-005 (캡션 포함) |

시나리오를 바꾸면 `stepIndex`를 0으로 되돌리는 것까지 이 기능에서 해 둔다(OPSW-005 인수 조건과 같은 동작).

### (3) TypeScript 타입과 스키마 일치

| 후보 | 장점 | 단점 |
|---|---|---|
| a. 스키마에서 타입 자동 생성(json-schema-to-typescript) | 어긋날 수 없음 | 새 의존성 + 생성 단계 추가 |
| **b. 손으로 쓴 타입 + 테스트로 확인** | 의존성 없음, 읽기 쉬움 | 스키마 변경 시 타입도 고쳐야 함 |

추천: **b**. `web/src/trace.ts`에 타입을 쓰고, Vitest 테스트 두 개로 일치를 확인한다: (1) 샘플 `s1.json`을 불러와 `Trace` 타입으로 다룰 수 있는지(타입 검사는 빌드의 `tsc`가 담당), (2) 스키마 JSON의 `required` 필드 목록과 타입의 키 목록이 같은지(최상위·step 둘 다). 스키마가 바뀌면 (2)가 실패해서 알려준다.

### (4) 버전

npm 기준 2026-11-21 최신 안정판을 쓰되, **`typescript`만 `~6.0.3`으로 고정**(위험 1). 주요 버전: vite 8, react 19, tailwindcss 4(`@tailwindcss/vite` 플러그인, 설정 파일 없음), vitest 5, eslint 10 + typescript-eslint 8, prettier 3. 컴포넌트 테스트용으로 `@testing-library/react`, `jsdom`을 추가한다. 정확한 버전은 Canvas Structure에 적는다.

### (5) 범위 밖이지만 기록할 것

- React Flow, dagre, prism-react-renderer는 이 기능에서 설치하지 않는다(OPSW-004·005가 자기 Canvas에서 추가).
- `base` 설정은 OPSW-009가 바꾸되, 이 기능에서 모든 trace 경로를 `BASE_URL` 기준으로 만들어 둔다.

## 열린 질문

없음
