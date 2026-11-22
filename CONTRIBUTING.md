# CONTRIBUTING — 팀원 작업 규칙

작업을 시작하기 전에 꼭 읽어 주세요. 여기 있는 규칙을 어기면 다른 팀원의 작업까지 깨집니다. 자세한 규칙의 원본은 [AGENTS.md](AGENTS.md)입니다.

## 0. 처음 한 번

[README의 프로젝트 셋업](README.md#프로젝트-셋업)을 끝까지 따라 하고, 마지막 "셋업 확인 체크리스트"를 모두 통과했는지 확인합니다.

## 1. 규칙 원본은 `AGENTS.md` 하나

- Codex는 `AGENTS.md`를 바로 읽고, Claude Code는 `CLAUDE.md`를 거쳐 같은 파일을 읽습니다. AI에게 규칙을 따로 설명할 필요가 없습니다.
- `AGENTS.md`를 고치면 모든 팀원의 AI 동작이 바뀝니다. 혼자 고치지 말고 PR로 합의한 뒤 바꿉니다.

## 2. SPDD 순서와 커맨드 쓰는 법

```
spdd-analysis OPSW-00N
  → spdd-reasons-canvas OPSW-00N
  → (팀원과 Canvas 검토)
  → spdd-generate <Canvas 경로>
  → PR
```

- 커맨드 앞에 **`/`를 붙이지 않습니다.** 붙이면 도구가 자기 명령으로 해석해 "알 수 없는 명령"이 됩니다.
- **Canvas(`spdd/prompt/`)는 손으로 고치지 않습니다.**
  - 로직·요구사항이 바뀌면 `spdd-prompt-update`
  - 리팩터링을 했으면 `spdd-sync`
- Canvas를 거치는 건 **기능 코드만**입니다. 설정·CI 작업은 일반 PR로 합니다.
- 커맨드 설명: `spdd/commands/spdd-*.md`

## 3. Git 흐름

1. 자기 담당 Issue 확인. **Issue 번호 = OPSW 번호**입니다 (OPSW-002 = #2, …, OPSW-009 = #9).
2. `spdd-analysis`가 `feat/OPSW-00N-<이름>` 브랜치를 만들어 줍니다.
3. PR 본문에 `Closes #N`과 Canvas 경로를 적습니다.
4. **다른 팀원 1명 승인** 후 머지합니다. **`main`에 직접 푸시하지 않습니다.**
5. 커밋 메시지는 Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`, `test:`, `refactor:`).

협업 과정이 채점 대상입니다. 리뷰할 때 승인만 누르지 말고 코멘트를 남겨 주세요. `spdd-code-review <Canvas 경로>`를 쓰면 Canvas 기준으로 리뷰할 수 있습니다.

## 4. trace JSON은 웹과 Python 사이의 유일한 약속

- 웹은 `web/public/traces/*.json`만 읽습니다. Python 코드에 직접 의존하지 않습니다.
- 형식을 바꾸려면 **팀 합의 → `trace_schema/` 수정 → Canvas** 순서로 합니다.
- 꼭 알아야 할 규칙:
  - 0단계의 변경 비교 기준은 `initialState`
  - START/END 노드 id는 `__start__`, `__end__`
  - 아무것도 반환하지 않은 노드의 `updates` 값은 `{}` (LangGraph는 `None`을 줌)
  - 엣지로 직접 이어진 두 노드는 같은 단계에 있을 수 없음
- 형식 정의: `trace_schema/trace.schema.json`, 예시: `trace_schema/examples/s1.sample.json`

## 5. 절대 금지

- **실제 LLM 호출, API 키 사용.** 시나리오는 가짜 모델로만 실행합니다.
- **Python 파일을 인코딩·줄바꿈 지정 없이 쓰기.** 항상 `encoding="utf-8"`, 쓸 때는 `newline="\n"`도 붙입니다. Windows 기본값(cp949, CRLF)으로 쓰면 trace 결과가 실행할 때마다 달라집니다.
- **승인 없는 새 의존성.** Canvas의 Structure에 적고 PR에서 승인받습니다.

## 6. PR 전에 반드시 돌릴 것

```bash
uv run pytest
uv run python -m trace_schema.validate web/public/traces/*.json
npm --prefix web test && npm --prefix web run build   # 웹을 건드렸다면
```

CI(GitHub Actions)도 PR마다 같은 검사를 돌립니다. 빨간불이면 머지하지 않습니다.

## 7. 일정상 주의

- **OPSW-002(웹 뼈대)와 OPSW-003(trace 추출기)이 늦으면 나머지가 모두 멈춥니다.** 1일차에 바로 시작합니다.
- 웹 담당은 추출기를 기다리지 말고 `trace_schema/examples/s1.sample.json`으로 먼저 개발합니다.
- 일정이 밀리면 OPSW-008(시나리오 4)부터 뺍니다.
- OPSW-006·008 담당: 조건부 엣지 라벨은 LangGraph `path_map`의 키를 노드 이름과 다르게 지정해야 표시됩니다.

## 8. PR 리뷰하는 법

리뷰어로 지정되면 GitHub 알림이 옵니다. **하루 안에** 리뷰해 주세요. 리뷰의 목적은 버그 찾기보다 **"Canvas에 약속한 대로 만들었는가"**와 **"다른 사람 작업과의 약속을 깨지 않았는가"**를 확인하는 것입니다. 보통 15~20분이면 충분합니다.

### 순서

1. **PR 본문 읽기**: 관련 Issue(`Closes #N`), Canvas 경로, 변경 요약, "Canvas와 다르게 한 것"
2. **Canvas 읽기** (`spdd/prompt/…md`, PR의 **Files changed** 탭에 있음)
   - **R — Requirements**: 이 PR이 끝내야 하는 인수 조건
   - **S — Structure**: 만들거나 고친다고 한 파일 목록
   - **S — Safeguards**: 절대 어기면 안 되는 것
3. **코드 보기**: Files changed 탭에서 Structure에 적힌 파일 위주로 봅니다
4. **직접 실행** (레포 루트)
   ```bash
   gh pr checkout <PR 번호>        # PR 브랜치로 이동
   # PR 본문 체크리스트에 적힌 검증 명령을 그대로 실행
   git switch main                  # 끝나면 돌아오기
   ```
5. **(선택) AI 리뷰**: AI 도구에 `spdd-code-review <Canvas 경로>` 입력 → 결론과 지적 사항 참고
6. **리뷰 남기기**: Files changed 탭 오른쪽 위 **Review changes**
   - 문제 없음 → **Approve** + 무엇을 확인했는지 한두 줄 (예: "인수 조건 5개 테스트 확인, 로컬 실행 확인")
   - 고칠 점 있음 → 해당 줄 왼쪽 **+**로 코멘트 → **Request changes**

### 확인할 것

- [ ] **CI**: Checks 탭에서 `python`, `web` 둘 다 초록. 웹을 바꾼 PR이면 `web`의 Install · Test · Build가 `skipped`가 아님
- [ ] **체크리스트**: PR 본문에서 `[x]`로 체크된 항목이 실제로 맞음 (직접 실행해 본 결과와 같음)
- [ ] **인수 조건**: Canvas R의 항목마다 구현과 테스트가 있음
- [ ] **범위**: Canvas Structure에 없는 파일·의존성이 추가되지 않음
- [ ] **약속**: trace 형식(`trace_schema/`), 패널 props, 시나리오 파일 형식처럼 다른 작업이 기대는 것이 바뀌지 않음. 바뀌었다면 해당 담당자가 알고 있음
- [ ] **이해**: 읽고 이해가 안 되는 코드가 없음. 있으면 질문 코멘트 (질문도 좋은 리뷰입니다)

### 안 봐도 되는 것

- `package-lock.json`, `uv.lock` 같은 잠금 파일
- 들여쓰기·따옴표 같은 포맷 (Prettier와 CI가 검사)
- trace JSON 내용 하나하나 (검증기와 CI가 검사)

### 코멘트 쓰는 법

- 앞에 **[필수]** 또는 **[제안]**을 붙입니다. [필수]만 머지 전에 고치고, [제안]은 작성자가 판단합니다
- 이유를 함께 씁니다. 예: "[필수] `/traces/s1.json` 절대 경로는 배포 시 깨짐 (Canvas Safeguards). `BASE_URL`을 써 주세요"

### PR 작성자는

- 코멘트마다 답을 답니다 (고쳤으면 커밋 해시, 안 고치면 이유)
- 다 고쳤으면 PR 오른쪽 Reviewers의 🔄 버튼으로 다시 리뷰를 요청합니다
- Canvas와 다르게 고쳤다면 `spdd-sync <Canvas 경로>`로 Canvas에 반영합니다
