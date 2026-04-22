from __future__ import annotations

from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from app.agents.roles import ROLE_DESCRIPTIONS


class GraphState(TypedDict):
    prompt: str
    memory_summary: str
    role_plan: list[dict[str, str]]
    final_prompt: str


def recall_memory(state: GraphState) -> GraphState:
    prompt = state["prompt"]
    state["memory_summary"] = f"Relevant memory for: {prompt[:160]}"
    return state


def assign_roles(state: GraphState) -> GraphState:
    state["role_plan"] = [
        {"role": role, "responsibility": description}
        for role, description in ROLE_DESCRIPTIONS.items()
        if role != "tool_runner"
    ]
    return state


def compose_prompt(state: GraphState) -> GraphState:
    sections = [
        "You are coordinating multiple agent roles with shared context.",
        f"User request: {state['prompt']}",
        f"Memory summary: {state['memory_summary']}",
    ]
    state["final_prompt"] = "\n".join(sections)
    return state


def build_state_graph() -> Any:
    graph = StateGraph(GraphState)
    graph.add_node("recall_memory", recall_memory)
    graph.add_node("assign_roles", assign_roles)
    graph.add_node("compose_prompt", compose_prompt)
    graph.add_edge(START, "recall_memory")
    graph.add_edge("recall_memory", "assign_roles")
    graph.add_edge("assign_roles", "compose_prompt")
    graph.add_edge("compose_prompt", END)
    return graph.compile()

