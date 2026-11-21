# OPSW-007 시나리오 3: 여행 계획 (병렬 실행 + reducer)

담당: B · @leesoochan85 (Codex)
일정: 4~5일차

## 유저 스토리

사이트를 보는 사람으로서, 여러 에이전트가 동시에 실행되고 각자 반환한 값이 State에서 하나로 합쳐지는 모습을 보고 싶다. 그래야 병렬 실행과 reducer를 이해할 수 있다.

## 인수 조건

- [ ] `scenarios/s3_travel.py`: 항공 · 숙소 · 맛집 에이전트를 병렬 실행 → 취합 노드
- [ ] 병렬 3노드가 같은 단계의 `activeNodes`에 함께 들어간다
- [ ] reducer가 있는 State 필드(예: `Annotated[list, operator.add]`)가 있어서, 노드별 `updates`와 합쳐진 `state`가 다르게 보인다
- [ ] 캡션이 "세 에이전트가 각자 반환한 값을 reducer가 합쳤다"는 것을 설명한다
- [ ] OPSW-003 추출기로 `web/public/traces/s3.json`을 만들고 검증·결정성 테스트를 통과한다 (병렬 노드 순서가 실행마다 바뀌지 않아야 함)

## 범위 밖

- 동적 개수 병렬(Send API)

## 참고

- 설계 문서 §5.1 시나리오 3, §6.3 (updates와 state를 둘 다 저장하는 이유)
- OPSW-003 추출기
