from collections.abc import Awaitable, Callable

from app.domain import detect_country
from app.graph.state import AgentState, AgentStateUpdate, SourceDict
from app.llm.base import LLMClient
from app.prompts.templates import build_rag_prompt
from app.rag.retriever import Retriever


def resolve_country_node(state: AgentState) -> AgentStateUpdate:
    user_message = state.get("user_message", "")
    detected_country = detect_country(user_message)
    current_country = state.get("country")
    pending_question = state.get("pending_question")

    if detected_country is not None:
        return {
            "country": detected_country,
            "pending_question": None,
            "effective_question": pending_question or user_message,
            "needs_clarification": False,
        }

    if current_country is not None:
        return {
            "country": current_country,
            "effective_question": user_message,
            "needs_clarification": False,
        }

    return {
        "country": None,
        "pending_question": user_message,
        "effective_question": None,
        "needs_clarification": True,
    }


def route_after_country_resolution(state: AgentState) -> str:
    if state.get("needs_clarification"):
        return "ask_clarification"

    return "generate_answer"


def ask_clarification_node(state: AgentState) -> AgentStateUpdate:
    return {
        "answer": (
            "Уточните, пожалуйста, для какой страны вас интересуют правила "
            "международной стажировки: Германия или Франция?"
        ),
        "sources": [],
        "needs_clarification": True,
    }


def create_rag_answer_node(
    retriever: Retriever,
    llm_client: LLMClient,
) -> Callable[[AgentState], Awaitable[AgentStateUpdate]]:
    async def generate_rag_answer_node(state: AgentState) -> AgentStateUpdate:
        country = state.get("country")
        effective_question = (
            state.get("effective_question")
            or state.get("user_message", "")
        )

        if country is None:
            return {
                "answer": (
                    "Уточните, пожалуйста, для какой страны вас интересуют правила "
                    "международной стажировки: Германия или Франция?"
                ),
                "sources": [],
                "needs_clarification": True,
            }

        retrieved_chunks = retriever.retrieve(
            query=effective_question,
            country=country,
            top_k=4,
        )

        sources: list[SourceDict] = [
            {
                "file": item.chunk.file,
                "chunk_id": item.chunk.chunk_id,
                "score": round(item.score, 4),
            }
            for item in retrieved_chunks
        ]

        if not retrieved_chunks:
            return {
                "answer": "В базе знаний нет информации для ответа на этот вопрос.",
                "sources": [],
                "needs_clarification": False,
            }

        prompt = build_rag_prompt(
            question=effective_question,
            country=country,
            retrieved_chunks=retrieved_chunks,
        )

        answer = await llm_client.generate(prompt)

        return {
            "answer": answer,
            "sources": sources,
            "needs_clarification": False,
        }

    return generate_rag_answer_node