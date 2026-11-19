# spdd-code-review

## 목적

PR의 코드가 Canvas의 의도대로 만들어졌는지 검토한다. "버그 찾기"보다 "의도대로 됐는지"를 본다. **코드와 Canvas를 수정하지 않는다.**

## 입력

- Canvas 경로 (예: `spdd-code-review spdd/prompt/OPSW-006-…md`)
- 비교 기준: 기본은 `git diff main...HEAD`. PR 번호를 주면 `gh pr diff <번호>`.

## 출력

- 대화로 보고한다. 파일을 만들지 않는다.

## 절차

1. Canvas와 `AGENTS.md`를 읽는다.
2. diff를 읽는다.
3. 다음을 각각 확인한다:
   - R: 인수 조건마다 구현과 테스트가 있는가
   - O: Operations가 모두 구현됐고, 각 "완료 확인" 테스트가 존재하는가
   - S(Structure): Structure에 없는 파일·의존성이 추가되지 않았는가
   - N: 코딩 규칙(UI 문구 한국어, 식별자 영어, UTF-8/LF, 전역 상태 라이브러리 금지 등)을 지켰는가
   - S(Safeguards): 절대 규칙(실제 LLM 호출 금지, 웹은 traces JSON만 읽음 등)을 어기지 않았는가
4. Canvas에는 없는데 코드에 추가된 기능을 찾는다.
5. 가능하면 `AGENTS.md` 9절의 검증 명령을 실행해 결과를 확인한다.

## 멈춰야 할 때

- Canvas 경로가 없거나 이 PR과 관련된 Canvas를 찾을 수 없으면 멈추고 알린다.

## 완료 보고

- 어긋난 지점 목록: `파일:줄 — Canvas의 어느 항목과 어긋나는지 — 심각도(반드시 수정 / 권장)`
- Canvas에 없는데 추가된 것 목록
- 검증 명령 결과
- 결론: 승인 가능 / 수정 필요
