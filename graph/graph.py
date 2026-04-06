from langgraph.graph import StateGraph, END
from graph.state import AgentState
from graph.nodes import (
    llm_node,
    tool_node,
    clarification_node,
    policy_node,
    case_node
)

def route(state):
    action = state["next_action"]["type"]
    print(">>> ROUTING DECISION:", action)

    if action == "tool":
        return "tool"

    if action == "clarify":
        return "clarify"

    return "policy"


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("llm", llm_node)
    graph.add_node("tool", tool_node)
    graph.add_node("clarify", clarification_node)
    graph.add_node("policy", policy_node)
    graph.add_node("case", case_node)

    graph.set_entry_point("llm")

    graph.add_conditional_edges(
        "llm",
        route,
        {
            "tool": "tool",
            "clarify": "clarify",
            "policy": "policy"
        }
    )

    graph.add_edge("tool", "llm")
    graph.add_edge("clarify", "llm")
    graph.add_edge("policy", "case")
    graph.add_edge("case", END)

    return graph.compile()