"""리서처, 작가, 검토자가 공유 State에서 블로그 글을 완성한다."""

from typing import NotRequired, TypedDict, cast

from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langgraph.graph import END, START, StateGraph

ID = "s1"
TITLE = "블로그 글 작성"
CONCEPT = "StateGraph, 노드, 엣지, 공유 State의 부분 갱신"
INITIAL_STATE = {"topic": "LangGraph 입문"}
CAPTIONS = [
    "리서처는 주제(topic)를 읽고 조사 메모(notes)를 남깁니다.",
    "작가는 공유 State의 조사 메모(notes)를 읽고 초안(draft)을 씁니다.",
    "검토자는 초안(draft)을 읽고 피드백(feedback)을 추가합니다.",
]


class BlogState(TypedDict):
    topic: str
    notes: NotRequired[list[str]]
    draft: NotRequired[str]
    feedback: NotRequired[str]


def _fixed_reply(prompt: str, response: str) -> str:
    model = FakeListChatModel(responses=[response])
    return cast(str, model.invoke(prompt).content)


def researcher(state: BlogState) -> dict[str, list[str]]:
    reply = _fixed_reply(
        f"{state['topic']}의 핵심을 세 줄로 조사해 주세요.",
        "LangGraph는 노드와 엣지로 실행 흐름을 정의합니다.\n"
        "각 노드는 공유 State에서 필요한 값을 읽습니다.\n"
        "노드는 바꿀 필드만 반환해 State를 갱신합니다.",
    )
    return {"notes": reply.splitlines()}


def writer(state: BlogState) -> dict[str, str]:
    notes = "\n".join(state["notes"])
    draft = _fixed_reply(
        f"다음 조사 메모로 블로그 초안을 써 주세요.\n{notes}",
        "LangGraph에서는 리서처가 남긴 메모를 작가가 공유 State에서 읽습니다. "
        "작가는 초안만 반환하고, 이미 있는 메모는 State에 남습니다.",
    )
    return {"draft": draft}


def reviewer(state: BlogState) -> dict[str, str]:
    feedback = _fixed_reply(
        f"다음 초안에서 개선할 점을 한 문장으로 알려 주세요.\n{state['draft']}",
        "메모와 초안이 State에 함께 남는 예시를 한 줄 추가하면 더 이해하기 쉽습니다.",
    )
    return {"feedback": feedback}


NODES = {
    "researcher": ("리서처", researcher),
    "writer": ("작가", writer),
    "reviewer": ("검토자", reviewer),
}


def build_graph() -> StateGraph:
    graph = StateGraph(BlogState)
    for node_id, (_, function) in NODES.items():
        graph.add_node(node_id, function)

    graph.add_edge(START, "researcher")
    graph.add_edge("researcher", "writer")
    graph.add_edge("writer", "reviewer")
    graph.add_edge("reviewer", END)
    return graph
