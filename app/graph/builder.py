from typing import Any, cast

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from app.graph.nodes import (
    ask_clarification_node,
    create_rag_answer_node,
    resolve_country_node,
    route_after_country_resolution,
)
from app.graph.state import AgentState
from app.llm.base import LLMClient
from app.rag.retriever import Retriever


def build_agent_graph(
    retriever: Retriever,
    llm_client: LLMClient,
):
    workflow = StateGraph(AgentState)

    workflow.add_node("resolve_country", resolve_country_node)
    workflow.add_node("ask_clarification", ask_clarification_node)

    generate_answer_node = cast(
        Any,
        create_rag_answer_node(
            retriever=retriever,
            llm_client=llm_client,
        ),
    )

    workflow.add_node("generate_answer", generate_answer_node)

    workflow.add_edge(START, "resolve_country")

    workflow.add_conditional_edges(
        "resolve_country",
        route_after_country_resolution,
        {
            "ask_clarification": "ask_clarification",
            "generate_answer": "generate_answer",
        },
    )

    workflow.add_edge("ask_clarification", END)
    workflow.add_edge("generate_answer", END)

    checkpointer = InMemorySaver()
    return workflow.compile(checkpointer=checkpointer)