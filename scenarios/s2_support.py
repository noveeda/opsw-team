"""문의의 분류 결과를 공유 State에서 읽고 담당 노드로 보낸다."""

from typing import Literal, NotRequired, TypedDict

from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langgraph.graph import END, START, StateGraph

ID = "s2"
TITLE = "고객 문의 처리"
CONCEPT = "공유 State를 읽는 조건부 엣지와 라우팅"
INITIAL_STATE = {"inquiry": "같은 주문의 결제가 두 번 됐어요."}
CAPTIONS = [
    "분류 노드는 문의의 중복 결제 내용을 보고 category에 환불을 기록하며, 조건부 엣지는 그 값을 읽어 환불 노드로 보냅니다.",
    "환불 노드는 문의를 읽고 중복 결제에 대한 환불 접수 안내를 response에 남깁니다.",
]

Category = Literal["환불", "기술지원", "일반"]


class SupportState(TypedDict):
    inquiry: str
    category: NotRequired[Category]
    response: NotRequired[str]


def classify(state: SupportState) -> dict[str, Category]:
    model = FakeListChatModel(responses=["환불"])
    category = model.invoke(f"다음 고객 문의를 분류해 주세요: {state['inquiry']}").content
    if category in ("환불", "기술지원", "일반"):
        return {"category": category}
    raise ValueError(f"알 수 없는 문의 분류: {category}")


def route_by_category(state: SupportState) -> Category:
    return state["category"]


def refund(state: SupportState) -> dict[str, str]:
    return {"response": f"‘{state['inquiry']}’ 문의의 환불 요청을 접수했습니다."}


def technical_support(state: SupportState) -> dict[str, str]:
    return {"response": f"‘{state['inquiry']}’ 문의를 기술지원 담당자가 확인합니다."}


def general(state: SupportState) -> dict[str, str]:
    return {"response": f"‘{state['inquiry']}’ 문의를 고객지원 담당자가 확인합니다."}


NODES = {
    "classify": ("분류", classify),
    "refund": ("환불", refund),
    "technical_support": ("기술지원", technical_support),
    "general": ("일반", general),
}


def build_graph() -> StateGraph:
    graph = StateGraph(SupportState)
    for node_id, (_, function) in NODES.items():
        graph.add_node(node_id, function)

    graph.add_edge(START, "classify")
    paths = {"환불": "refund", "기술지원": "technical_support", "일반": "general"}
    graph.add_conditional_edges("classify", route_by_category, paths)
    for node_id in paths.values():
        graph.add_edge(node_id, END)
    return graph
