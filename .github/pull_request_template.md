## 관련 Issue

Closes #

## Canvas

`spdd/prompt/<Canvas 파일>.md` (설정·CI 작업이면 "해당 없음")

## 변경 요약

-

## 체크리스트

> 각 항목을 **직접 실행·확인한 뒤** `[x]`로 체크합니다.
> 이 PR과 관계없는 묶음은 항목마다 `[x]`로 체크하고 끝에 `— 해당 없음`을 붙입니다.

### 모든 PR

- [ ] **Python 테스트**: `uv run pytest` 실행 → 마지막 줄이 `N passed`이고 `failed`가 없음
- [ ] **CI**: 이 PR의 Checks 탭에서 `python`, `web` 둘 다 초록 체크
- [ ] **Issue 연결**: 위 "관련 Issue"에 `Closes #번호`를 적음 (설정 작업처럼 Issue가 없으면 해당 없음)

### `web/public/traces/`의 trace JSON을 바꾼 경우

- [ ] **trace 검증**: `uv run python -m trace_schema.validate web/public/traces/*.json` 실행 → 아무것도 출력되지 않고 끝남
- [ ] **결정성**: 추출기를 한 번 더 실행한 뒤 `git status` → `web/public/traces/`에 새 변경이 생기지 않음

### `web/`을 바꾼 경우

- [ ] **웹 테스트**: `npm --prefix web test` 실행 → 실패 0개
- [ ] **웹 빌드**: `npm --prefix web run build` 실행 → 오류 없이 끝남
- [ ] **CI 웹 단계**: Checks 탭 → `web` 열기 → Install · Test · Build 단계가 `skipped`가 아니라 초록 체크

### 기능 코드인 경우 (Canvas가 있는 작업)

- [ ] **Canvas 경로**: 위 "Canvas"에 `spdd/prompt/…md` 경로를 적음
- [ ] **Canvas와 코드 일치**: `spdd-code-review <Canvas 경로>` 실행 → 결론이 "승인 가능"
- [ ] **리팩터링 반영**: Canvas 작성 후 코드를 직접 고쳤다면 `spdd-sync <Canvas 경로>`를 실행함 (안 고쳤으면 해당 없음)
- [ ] **새 의존성**: 새로 추가한 패키지를 Canvas의 Structure에 적음 (추가한 패키지가 없으면 해당 없음)
