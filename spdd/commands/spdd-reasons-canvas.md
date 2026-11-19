# spdd-reasons-canvas

## 목적

분석 문서를 바탕으로, 코드 생성의 기준이 되는 구조화된 프롬프트(REASONS Canvas)를 만든다. **코드는 작성하지 않는다.**

## 입력

- 대상 ID (예: `spdd-reasons-canvas OPSW-003`)
- `spdd/analysis/<ID>-*-[Analysis]-*.md` 중 가장 최근 파일
- `requirements/<ID>-*.md`, `AGENTS.md`, 관련 코드

## 출력

- `spdd/prompt/<ID>-<YYYYMMDDHHmm>-[Feat]-<이름>.md` (버그 수정이면 `[Fix]`, 테스트만 다루면 `[Test]`)
- 형식: `spdd/template/reasons-canvas.md`

## 절차

1. 분석 문서와 요구사항을 읽는다.
2. R: 요구사항의 인수 조건을 빠짐없이 옮기고, 각각의 확인 방법을 적는다.
3. E: 등장하는 엔티티와 필드를 적는다. trace 관련 필드명은 `trace_schema/trace.schema.json`과 정확히 같게 쓴다.
4. A: 분석에서 추천한 설계 방향을 적는다.
5. S: 만들거나 고칠 파일 경로를 모두 적는다. 새 의존성이 있으면 이름·버전·이유를 적는다.
6. O: 구현 단계를 나눈다. 각 단계는 테스트 하나 이상으로 확인할 수 있는 크기여야 하고, "완료 확인"에 테스트 이름이나 명령을 적는다.
7. N, S: `AGENTS.md`를 따른다는 기본 문장을 두고, 이 기능에만 해당하는 규칙·제약을 추가한다.
8. 출력 경로에 저장한다.

## 멈춰야 할 때

- 분석 문서가 없으면 멈추고 `spdd-analysis <ID>`를 먼저 실행하라고 안내한다.
- 분석 문서의 "열린 질문"이 "없음"이 아니면 멈추고 그 질문들을 사용자에게 묻는다.

## 완료 보고

- 저장한 파일 경로
- Operations 개수와 각 단계 제목
- 다음 단계: Canvas를 팀원과 검토한 뒤 `spdd-generate <Canvas 경로>`
