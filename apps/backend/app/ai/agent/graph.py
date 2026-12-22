from functools import lru_cache

from langgraph.graph import END, START, StateGraph

from app.ai.agent.nodes import (
    entry_router,
    node_cancel,
    node_compose_reply,
    node_confirm,
    node_gather,
    node_propose_write,
    node_route,
)
from app.ai.agent.state import ChaserGraphState


def _after_gather(state: ChaserGraphState) -> str:
    return "propose" if state.get("write_intent") else "compose"


@lru_cache(maxsize=1)
def get_chaser_graph():
    graph = StateGraph(ChaserGraphState)

    graph.add_node("classify", node_route)
    graph.add_node("gather", node_gather)
    graph.add_node("propose", node_propose_write)
    graph.add_node("compose", node_compose_reply)
    graph.add_node("confirm", node_confirm)
    graph.add_node("cancel", node_cancel)

    graph.add_conditional_edges(
        START,
        entry_router,
        {
            "confirm": "confirm",
            "cancel": "cancel",
            "classify": "classify",
        },
    )
    graph.add_edge("classify", "gather")
    graph.add_conditional_edges(
        "gather",
        _after_gather,
        {
            "propose": "propose",
            "compose": "compose",
        },
    )
    graph.add_edge("propose", END)
    graph.add_edge("compose", END)
    graph.add_edge("confirm", END)
    graph.add_edge("cancel", END)

    return graph.compile()