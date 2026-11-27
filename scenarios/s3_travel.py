"""항공·숙소·맛집 에이전트의 추천을 공유 State에서 합친다."""

from operator import add
from typing import Annotated, NotRequired, TypedDict, cast

from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langgraph.graph import END, START, StateGraph

ID = "s3"
TITLE = "여행 계획"
CONCEPT = "병렬 실행과 reducer를 통한 공유 State 병합"
INITIAL_STATE = {"destination": "제주", "recommendations": []}
CAPTIONS = [
    "항공·숙소·맛집 에이전트가 같은 단계에서 각자 추천을 한 건씩 반환합니다. "
    "리듀서(reducer)가 세 반환값을 공유 State의 추천 목록(recommendations) 하나로 합칩니다.",
    "취합 노드는 합쳐진 추천 목록을 읽어 여행 계획(itinerary)을 만듭니다.",
]


class TravelState(TypedDict):
    destination: str
    recommendations: Annotated[list[str], add]
    itinerary: NotRequired[str]


def _recommend(prompt: str, response: str) -> dict[str, list[str]]:
    model = FakeListChatModel(responses=[response])
    recommendation = cast(str, model.invoke(prompt).content)
    return {"recommendations": [recommendation]}


def flight(state: TravelState) -> dict[str, list[str]]:
    return _recommend(
        f"{state['destination']}까지 가는 항공편을 한 건 추천해 주세요.",
        "김포에서 제주로 가는 오전 9시 항공편",
    )


def food(state: TravelState) -> dict[str, list[str]]:
    return _recommend(
        f"{state['destination']}에서 먹을 음식과 장소를 한 곳 추천해 주세요.",
        "제주 동문시장에서 고기국수 먹기",
    )


def hotel(state: TravelState) -> dict[str, list[str]]:
    return _recommend(
        f"{state['destination']}에서 머물 숙소를 한 곳 추천해 주세요.",
        "제주시 시내에 있는 호텔에서 1박",
    )


def gather(state: TravelState) -> dict[str, str]:
    heading = f"{state['destination']} 여행 계획"
    itinerary = "\n".join([heading, *state["recommendations"]])
    return {"itinerary": itinerary}


NODES = {
    "flight": ("항공", flight),
    "food": ("맛집", food),
    "hotel": ("숙소", hotel),
    "gather": ("취합", gather),
}


def build_graph() -> StateGraph:
    graph = StateGraph(TravelState)
    for node_id, (_, function) in NODES.items():
        graph.add_node(node_id, function)

    parallel_nodes = ["flight", "food", "hotel"]
    for node_id in parallel_nodes:
        graph.add_edge(START, node_id)
    graph.add_edge(parallel_nodes, "gather")
    graph.add_edge("gather", END)
    return graph
