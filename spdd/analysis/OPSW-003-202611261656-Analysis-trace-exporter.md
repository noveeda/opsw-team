# OPSW-003 trace 추출기 + 시나리오 1 — 분석

- ID: OPSW-003
- 요구사항: `requirements/OPSW-003-trace-exporter.md`
- 작성일: 2026-11-26

## 요구사항 요약

- 인수 조건은 13개다. `scenarios/export_trace.py`는 시나리오를 실행해 `web/public/traces/<id>.json`을 저장한다. 첫 시나리오 `s1_blog.py`는 리서처 → 작가 → 검토자 순서로 실행하며 각 노드는 `langchain-core`의 가짜 모델을 사용한다.
- LangGraph의 슈퍼스텝마다 한 단계를 만들고, 병렬 노드는 그 단계에 묶는다. `initialState`에는 그래프 입력을, `updates`에는 노드별 반환값을, `state`에는 reducer 적용 후 전체 상태를 담는다. 빈 반환은 `{}`로 기록한다.
- 컴파일된 그래프에서 노드와 엣지를 추출하고, 전체 시나리오 소스와 노드 함수의 줄 범위를 넣는다. 시나리오에 정의된 캡션의 개수가 실행 단계 수와 다르면 오류를 낸다.
- 출력은 기존 스키마와 검증기를 통과해야 하며 같은 입력으로 두 번 생성하면 바이트까지 같아야 한다. 이 동작을 `scenarios/tests/`의 pytest 테스트로 검증한다.

## 도메인 개념

- **공유 State**는 노드가 읽는 공용 데이터다. 노드는 바뀐 필드만 반환할 수 있다. 블로그 시나리오에서는 `topic`으로 시작해 `notes`, `draft`, `feedback`을 차례로 추가한다.
- **슈퍼스텝**은 같은 시점에 실행 가능한 노드의 묶음이다. 상태 변경이 없는 실행에도 한 단계가 필요하다. `__start__`와 `__end__`는 그래프 구조에 포함하고, 타임라인은 실제 작업 노드의 실행을 보여준다.
- **Reducer**는 각 노드가 쓴 값을 상태에 적용하는 규칙이다. 노드별 `updates`와 병합 후 `state`를 모두 저장해야 OPSW-007에서 그 차이를 보여줄 수 있다.
- **Trace**의 최상위 필드는 `id`, `title`, `concept`, `graph`, `source`, `nodeCode`, `initialState`, `steps`다. 각 단계는 `index`, `activeNodes`, `caption`, `updates`, `state`를 가지며 `index`는 0부터 이어진다.

## 관련 기존 코드

| 경로 | 관련 내용 |
|---|---|
| `trace_schema/trace.schema.json` | JSON 필드명과 타입, 필수 필드를 정의한다. `updates`의 각 값은 객체다. |
| `trace_schema/validate.py` | `validate_trace`가 형식, 연속된 단계 번호, 엣지의 양끝, 코드 범위, 같은 단계에 들어갈 수 있는 노드를 검사한다. |
| `trace_schema/examples/s1.sample.json`, `web/public/traces/s1.json` | 기존 예시와 웹이 현재 읽는 샘플이다. 새 추출기로 웹용 `s1.json`을 생성한다. |
| `web/src/trace.ts`, `web/src/loadTraces.ts` | React는 기존 Trace 타입과 `/traces/<id>.json` 경로를 사용한다. |
| `pyproject.toml`, `uv.lock`, `.github/workflows/ci.yml` | Python 의존성과 pytest 탐색 경로를 관리한다. CI는 pytest와 trace 검증 명령을 실행한다. |
| `requirements/OPSW-006-scenario-2-routing.md`, `requirements/OPSW-007-scenario-3-parallel.md`, `requirements/OPSW-008-scenario-4-loop.md` | 후속 시나리오는 같은 추출기로 조건부 엣지, 병렬 실행, 노드 재실행을 기록한다. |

## 위험 요소

- `values` 이벤트는 쓰기가 없는 단계에서 생략될 수 있다. 체크포인트와 작업 이벤트로 단계 경계를 잡고, `{}`와 `None`을 반환하는 두 노드가 순차 실행되는 테스트를 둔다. 체크포인트는 다음에 실행할 노드 목록도 가지므로 작업 단계와 완료 후 스냅샷의 대응을 테스트한다. [LangGraph 스트리밍 문서](https://docs.langchain.com/oss/python/langgraph/streaming#debug) · [체크포인터 문서](https://docs.langchain.com/oss/python/langgraph/checkpointers#super-steps)
- 병렬 노드의 완료 순서를 그대로 저장하면 JSON이 달라질 수 있다. 노드와 단계 내 노드 ID를 고정 순서로 직렬화하고, reducer가 만든 리스트 등의 값은 LangGraph가 합친 그대로 보존한다. 실행 ID나 타임스탬프는 trace 필드에 포함하지 않는다.
- 소스 파일과 줄 범위를 서로 다른 기준으로 읽으면 코드 강조가 어긋날 수 있다. 시나리오 파일 하나에서 전체 소스와 노드 함수 위치를 가져오고, 해당 줄에 실제 함수 선언이 있는지 검증한다.
- 새 의존성은 REASONS Canvas의 Structure에 버전과 용도를 명시하고 PR에서 승인받는다. 후속 시나리오가 재사용할 수 있도록 시나리오 모듈과 추출기의 입력 계약을 Canvas에서 정의한다.

## 설계 방향

| 후보 | 장점 | 단점 |
|---|---|---|
| A. 메모리 체크포인터와 `debug`·`updates` 스트림을 함께 사용 | 한 번의 실행에서 작업 시작·완료, 슈퍼스텝 경계, 단계 후 상태, 노드별 갱신을 확인할 수 있다. | 스트림 이벤트와 스냅샷의 대응을 설치할 버전에서 통합 테스트로 검증해야 한다. |
| B. 실행 후 `get_state_history()`로 스냅샷을 읽고 노드 반환값을 실행 중 별도로 기록 | 저장된 스냅샷으로 시간순 상태 변화를 확인할 수 있다. | 별도 기록을 스냅샷과 연결해야 하며, 병렬 반환값 수집과 반복 노드 식별을 위한 기록 로직이 늘어난다. |

추천은 A다. 매 실행에 새 `InMemorySaver`를 쓰고, `debug`의 작업·체크포인트 이벤트를 단계의 기준으로 삼는다. `updates`에서 노드별 반환을 읽고, 각 단계의 상태는 해당 단계 완료 직후 체크포인트에서 가져온다. 이 방식은 실행 순서와 실제 상태 병합을 LangGraph에 맡기고 시나리오에 기록용 로직을 추가할 필요를 줄인다. [LangGraph 스트리밍 문서](https://docs.langchain.com/oss/python/langgraph/streaming#multiple-modes-at-once)

## 열린 질문

없음.
