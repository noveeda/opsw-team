# spdd-prompt-update

## 목적

요구사항이나 로직이 바뀌었을 때, 코드보다 **Canvas를 먼저** 고치고 바뀐 부분만 다시 생성한다. (요구사항 → Canvas → 코드)

## 입력

- Canvas 경로와 바뀐 내용 설명 (예: `spdd-prompt-update spdd/prompt/OPSW-005-…md 재생 속도에 4x 추가`)
- 요구사항이 바뀐 것이라면 `requirements/<ID>-*.md`도 함께 수정 대상이다.

## 출력

- 같은 Canvas 파일을 수정 (새 파일을 만들지 않는다)
- Canvas 끝 "변경 이력"에 한 줄 추가: `YYYY-MM-DD <무엇을 왜 바꿨는지>`
- 바뀐 Operation에 대한 코드 변경 (`spdd-generate`와 같은 방식)

## 절차

1. Canvas와 바뀐 내용을 읽는다.
2. 영향받는 섹션(R·E·A·S·O·N·S)만 고친다. 영향 없는 섹션은 건드리지 않는다.
3. 요구사항 자체가 바뀌었으면 `requirements/<ID>-*.md`의 인수 조건도 같게 고친다.
4. 변경 이력을 추가하고, 수정된 Canvas를 사용자에게 보여준다.
5. Canvas 변경을 커밋한다: `docs(<ID>): Canvas 갱신 — <요약>`
6. 이 Canvas로 이미 구현된 코드가 있을 때만(Structure의 파일이 존재할 때만), 바뀌거나 새로 생긴 Operation을 `spdd/commands/spdd-generate.md`의 절차대로 구현한다. 코드가 아직 없으면 여기서 끝내고 `spdd-generate`를 안내한다.

## 멈춰야 할 때

- 바뀐 내용이 trace 형식(`trace_schema/`) 변경을 요구하면 멈추고 팀 합의가 필요하다고 알린다.
- 바뀐 내용이 이 Canvas의 범위를 벗어나 다른 기능(ID)에 속하면 멈추고 어느 ID인지 알린다.

## 완료 보고

- 고친 섹션 목록과 변경 이력 줄
- 다시 생성한 Operation과 커밋 해시, 검증 명령 결과
