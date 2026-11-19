# spdd-generate

## 목적

REASONS Canvas의 Operations를 순서대로, 하나씩 테스트와 함께 구현한다. Canvas에 적힌 것만 만든다.

## 입력

- Canvas 경로 (예: `spdd-generate spdd/prompt/OPSW-003-202611201030-Feat-trace-exporter.md`)
- 선택: 특정 Operation 번호만 (예: `… O3`)
- `AGENTS.md`

## 출력

- Canvas의 Structure에 적힌 경로의 코드와 테스트
- Operation마다 커밋 1개 (Conventional Commits, 메시지에 ID 포함. 예: `feat(OPSW-003): O2 슈퍼스텝 단위로 단계 묶기`)

## 절차

1. Canvas 전체와 `AGENTS.md`를 읽는다.
2. Operations를 번호 순서대로 하나씩 진행한다. 각 Operation마다:
   0. 이 Operation의 "완료 확인" 테스트가 이미 있고 통과하면 건너뛰고, 완료 보고에 "이미 구현됨"으로 적는다.
   1. "완료 확인"에 적힌 테스트를 먼저 작성한다. 테스트 시나리오가 필요하면 `spdd/template/test-scenarios.md` 형식을 참고한다.
   2. 테스트를 실행해 **실패하는 것을 확인**한다.
   3. 테스트를 통과시키는 최소한의 코드를 작성한다.
   4. 테스트를 실행해 통과를 확인한다.
   5. 커밋한다.
3. Norms와 Safeguards를 지킨다. Structure에 없는 파일·의존성을 추가하지 않는다.
4. 모든 Operation이 끝나면 `AGENTS.md` 9절의 검증 명령 중 해당하는 것을 모두 실행한다.

## 멈춰야 할 때

- Canvas대로 하면 테스트를 통과시킬 수 없거나, Canvas가 실제 코드와 맞지 않으면 멈춘다. 코드를 Canvas와 다르게 만들지 말고, 무엇이 충돌하는지 설명한 뒤 `spdd-prompt-update`를 제안한다.
- Structure에 없는 새 의존성이 필요하면 멈추고 사용자에게 묻는다.
- 검증 명령이 실패하면 원인을 보고하고, 고치는 것이 Canvas 범위 안일 때만 고친다.

## 완료 보고

- 완료한 Operation 목록과 각 커밋 해시
- 실행한 검증 명령과 결과(통과/실패 수)
- 다음 단계: PR 생성 (본문에 Issue 번호와 Canvas 경로)
