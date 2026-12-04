"""작성자와 비평가가 공유 State를 읽어 코드를 고치고 종료한다."""

from typing import Literal, NotRequired, TypedDict, cast

from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langgraph.graph import END, START, StateGraph

ID = "s4"
TITLE = "코드 작성·리뷰"
CONCEPT = "공유 State의 반복 횟수, 순환과 종료 조건"
INITIAL_STATE = {"task": "문자열의 앞뒤 공백을 제거하고 소문자로 바꾸세요.", "iteration": 0}
CAPTIONS = [
    "작성자가 첫 초안을 남기고 반복 횟수(iteration)를 1로 올립니다.",
    "비평가가 초안에 공백 제거가 빠진 것을 확인하고 수정 필요 판정을 남깁니다.",
    "작성자가 피드백을 읽고 공백 제거를 추가해 두 번째 초안을 남깁니다.",
    "비평가가 소문자 변환도 필요하다는 피드백을 남겨 다시 작성자로 돌아갑니다.",
    "작성자가 두 번째 피드백을 반영해 공백 제거와 소문자 변환을 모두 적용합니다.",
    "비평가가 두 조건을 확인해 통과 판정을 남기고 반복을 끝냅니다.",
]

STRIP_FEEDBACK = "앞뒤 공백을 제거하세요."
LOWER_FEEDBACK = "소문자로 변환하세요."

Verdict = Literal["수정 필요", "통과"]


class CodeReviewState(TypedDict):
    task: str
    iteration: int
    draft: NotRequired[str]
    feedback: NotRequired[str]
    verdict: NotRequired[Verdict]


def writer(state: CodeReviewState) -> dict[str, int | str]:
    iteration = state["iteration"] + 1
    previous_draft = state.get("draft", "")
    feedback = state.get("feedback")
    expression = "text"
    if feedback == STRIP_FEEDBACK or ".strip()" in previous_draft:
        expression += ".strip()"
    if feedback == LOWER_FEEDBACK or ".lower()" in previous_draft:
        expression += ".lower()"
    model = FakeListChatModel(responses=[f"def normalize(text):\n    return {expression}\n"])
    draft = model.invoke(f"{state['task']}\n이전 피드백: {state.get('feedback', '없음')}").content
    return {"iteration": iteration, "draft": cast(str, draft)}


def reviewer(state: CodeReviewState) -> dict[str, str]:
    draft = state["draft"]
    verdict: Verdict = "수정 필요"
    if ".strip()" not in draft:
        feedback = STRIP_FEEDBACK
    elif ".lower()" not in draft:
        feedback = LOWER_FEEDBACK
    else:
        verdict = "통과"
        feedback = "공백 제거와 소문자 변환을 확인했습니다."
    model = FakeListChatModel(responses=[feedback])
    reply = model.invoke(f"{state['task']}\n리뷰할 초안:\n{draft}").content
    return {"verdict": verdict, "feedback": cast(str, reply)}


def route_by_verdict(state: CodeReviewState) -> Verdict:
    return state["verdict"]


NODES = {
    "writer": ("작성자", writer),
    "reviewer": ("비평가", reviewer),
}


def build_graph() -> StateGraph:
    graph = StateGraph(CodeReviewState)
    for node_id, (_, function) in NODES.items():
        graph.add_node(node_id, function)
    graph.add_edge(START, "writer")
    graph.add_edge("writer", "reviewer")
    graph.add_conditional_edges("reviewer", route_by_verdict, {"수정 필요": "writer", "통과": END})
    return graph
