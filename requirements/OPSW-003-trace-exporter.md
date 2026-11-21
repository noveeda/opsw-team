# OPSW-003 trace 추출기 + 시나리오 1

담당: B · @leesoochan85 (Codex)
일정: 1~3일차

## 유저 스토리

팀원으로서 LangGraph 시나리오를 실제로 실행해 trace JSON을 뽑는 공통 추출기가 필요하다. 그래야 웹이 보여주는 state 변화와 코드가 실제 LangGraph 동작과 정확히 일치한다.

## 인수 조건

- [ ] `scenarios/export_trace.py`가 시나리오 모듈을 받아 trace JSON을 `web/public/traces/<id>.json`으로 쓴다
- [ ] `scenarios/s1_blog.py`: 리서처 → 작가 → 검토자 순차 그래프 (블로그 글 작성)
- [ ] LLM 자리에는 langchain-core의 가짜 채팅 모델만 쓴다. 실제 LLM 호출·API 키 없음
- [ ] 타임라인 한 칸 = LangGraph 슈퍼스텝 하나. 병렬 노드는 같은 단계의 `activeNodes`에 함께 들어간다
- [ ] 슈퍼스텝 구분은 체크포인트 기록(`get_state_history`, 입력 스냅샷인 step -1은 제외) 또는 `tasks`/`debug` 스트림으로 한다. `values` 청크 경계로 묶지 않는다 (아무것도 쓰지 않은 슈퍼스텝은 `values`가 나오지 않아 두 단계가 하나로 합쳐진다. 검증기가 엣지로 이어진 두 노드가 한 단계에 있으면 오류를 낸다)
- [ ] 노드가 `{}` 또는 `None`을 반환하면 LangGraph `updates` 스트림은 `None`을 준다. trace에는 `{}`로 정규화해 쓴다 (스키마는 `null`을 허용하지 않음)
- [ ] `updates`는 노드별 반환값, `state`는 reducer 적용 후 전체 state, `initialState`는 그래프 입력값
- [ ] 그래프 구조(`graph.nodes`, `graph.edges`)는 컴파일된 그래프에서 추출한다 (손으로 쓰지 않음). START/END id는 `__start__`/`__end__`
- [ ] `source`는 시나리오 .py 전체, `nodeCode`는 각 노드 함수의 줄 범위
- [ ] 캡션은 시나리오 .py 안에 단계별 문장 목록으로 두고, 개수가 실제 단계 수와 다르면 실패한다
- [ ] 출력이 `uv run python -m trace_schema.validate`를 통과한다
- [ ] 같은 시나리오를 두 번 추출한 결과가 바이트 단위로 같다 (Windows에서도: `encoding="utf-8"`, `newline="\n"`)
- [ ] 위 항목들이 pytest로 검증된다 (`scenarios/tests/`, `pyproject.toml`의 `testpaths`에 추가)

## 범위 밖

- 시나리오 2~4 (OPSW-006~008)
- 웹 화면

## 참고

- 설계 문서 §4 접근 2, §6.3 Trace JSON
- `trace_schema/` (스키마·검증기·샘플)
- LangGraph 스트리밍·체크포인터 문서: https://docs.langchain.com/oss/python/langgraph/streaming
