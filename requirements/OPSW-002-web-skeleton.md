# OPSW-002 웹 앱 뼈대

담당: A · @noveeda (Claude Code)
일정: 1~2일차

## 유저 스토리

팀원으로서 trace JSON을 읽어 대시보드 화면 틀을 띄우는 웹 앱 뼈대가 필요하다. 그래야 그래프·State·타임라인·코드 기능을 각자 같은 구조 위에서 동시에 개발할 수 있다.

## 인수 조건

- [ ] `web/`에 Vite + React + TypeScript(strict) + Tailwind CSS 프로젝트가 있고 `npm --prefix web run build`가 성공한다
- [ ] ESLint, Prettier, Vitest가 설정되어 있고 `npm --prefix web test`가 성공한다
- [ ] `trace_schema/examples/s1.sample.json`을 `web/public/traces/s1.json`으로 복사해 사용한다
- [ ] `web/public/traces/`의 trace 목록을 읽어 상단 드롭다운에서 시나리오를 고를 수 있다 (목록 파일 방식 등 구체적인 방법은 Canvas에서 정한다)
- [ ] 대시보드 4영역의 빈 자리가 배치되어 있다: 그래프(왼쪽, 넓게) / State(오른쪽) / 코드(아래) / 캡션 + 타임라인(맨 아래)
- [ ] trace용 TypeScript 타입이 `trace_schema/trace.schema.json`의 필드와 일치한다 (`initialState`, `steps[].updates` 등)
- [ ] 선택한 시나리오의 `title`과 `concept`이 화면에 보인다

## 범위 밖

- 각 영역의 실제 기능 (OPSW-004, OPSW-005)
- 배포 (OPSW-009)
- 모바일 레이아웃

## 참고

- 설계 문서 §5.2 화면 구성, §6.1 사용 오픈소스, §6.2 폴더 구조, §6.4 코딩 규칙
- `trace_schema/trace.schema.json`
