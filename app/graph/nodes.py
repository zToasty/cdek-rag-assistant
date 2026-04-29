from collections.abc import Awaitable, Callable
import logging

from app.domain import detect_country
from app.graph.state import AgentState, AgentStateUpdate, MessageDict, SourceDict
from app.llm.base import LLMClient
from app.prompts.templates import build_contextualization_prompt, build_rag_prompt
from app.rag.retriever import Retriever


MAX_HISTORY_MESSAGES = 6
logger = logging.getLogger(__name__)


def resolve_country_node(state: AgentState) -> AgentStateUpdate:
    session_id = state.get("session_id", "unknown")
    user_message = state.get("user_message", "")
    detected_country = detect_country(user_message)
    current_country = state.get("country")

    if detected_country is not None:
        logger.info(
            "resolve_country session_id=%s detected_country=%s",
            session_id,
            detected_country,
        )
        return {
            "country": detected_country,
            "needs_clarification": False,
        }

    if current_country is not None:
        logger.info(
            "resolve_country session_id=%s fallback_country=%s",
            session_id,
            current_country,
        )
        return {
            "country": current_country,
            "needs_clarification": False,
        }

    logger.info(
        "resolve_country session_id=%s requires_clarification=true",
        session_id,
    )
    return {
        "country": None,
        "pending_question": user_message,
        "standalone_question": None,
        "needs_clarification": True,
    }


def route_after_country_resolution(state: AgentState) -> str:
    session_id = state.get("session_id", "unknown")
    if state.get("needs_clarification"):
        logger.info(
            "route_after_country_resolution session_id=%s route=ask_clarification",
            session_id,
        )
        return "ask_clarification"

    logger.info(
        "route_after_country_resolution session_id=%s route=contextualize_question",
        session_id,
    )
    return "contextualize_question"


def ask_clarification_node(state: AgentState) -> AgentStateUpdate:
    return {
        "answer": (
            "Уточните, пожалуйста, для какой страны вас интересуют правила "
            "международной стажировки: Германия или Франция?"
        ),
        "sources": [],
        "needs_clarification": True,
    }


def _clean_standalone_question(raw_text: str) -> str:
    cleaned = raw_text.strip()

    for prefix in (
        "Самостоятельный вопрос:",
        "Итоговый самостоятельный вопрос:",
        "Вопрос:",
        "Ответ:",
    ):
        if cleaned.lower().startswith(prefix.lower()):
            cleaned = cleaned[len(prefix):].strip()

    return cleaned.strip("\"'«» ")


def create_contextualize_question_node(
    llm_client: LLMClient,
) -> Callable[[AgentState], Awaitable[AgentStateUpdate]]:
    async def contextualize_question_node(state: AgentState) -> AgentStateUpdate:
        session_id = state.get("session_id", "unknown")
        country = state.get("country")
        user_message = state.get("user_message", "")
        pending_question = state.get("pending_question")
        messages = state.get("messages", [])
        last_standalone_question = state.get("last_standalone_question")

        if country is None:
            return {
                "standalone_question": user_message,
            }

        if (
            not messages
            and pending_question is None
            and last_standalone_question is None
        ):
            return {
                "standalone_question": user_message,
            }

        prompt = build_contextualization_prompt(
            user_message=user_message,
            country=country,
            messages=messages,
            pending_question=pending_question,
            last_standalone_question=last_standalone_question,
        )

        standalone_question = _clean_standalone_question(
            await llm_client.generate(prompt)
        )
        logger.info(
            "contextualize_question session_id=%s country=%s standalone_question=%r",
            session_id,
            country,
            standalone_question,
        )

        if not standalone_question:
            standalone_question = (
                pending_question
                or last_standalone_question
                or user_message
            )

        return {
            "standalone_question": standalone_question,
        }

    return contextualize_question_node


def create_rag_answer_node(
    retriever: Retriever,
    llm_client: LLMClient,
) -> Callable[[AgentState], Awaitable[AgentStateUpdate]]:
    async def generate_rag_answer_node(state: AgentState) -> AgentStateUpdate:
        session_id = state.get("session_id", "unknown")
        country = state.get("country")
        standalone_question = (
            state.get("standalone_question")
            or state.get("effective_question")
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
            query=standalone_question,
            country=country,
            top_k=4,
        )
        logger.info(
            "generate_rag_answer session_id=%s country=%s retrieved_chunks=%s",
            session_id,
            country,
            len(retrieved_chunks),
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
                "pending_question": None,
                "last_standalone_question": standalone_question,
            }

        prompt = build_rag_prompt(
            question=standalone_question,
            country=country,
            retrieved_chunks=retrieved_chunks,
        )

        answer = await llm_client.generate(prompt)
        
        if not answer:
            answer = "Не удалось сформировать ответ по найденному контексту."

        return {
            "answer": answer,
            "sources": sources,
            "needs_clarification": False,
            "pending_question": None,
            "last_standalone_question": standalone_question,
        }

    return generate_rag_answer_node


def save_turn_node(state: AgentState) -> AgentStateUpdate:
    user_message = state.get("user_message", "")
    answer = state.get("answer", "")
    messages = list(state.get("messages", []))

    if user_message:
        messages.append(
            MessageDict(
                role="user",
                content=user_message,
            )
        )

    if answer:
        messages.append(
            MessageDict(
                role="assistant",
                content=answer,
            )
        )

    return {
        "messages": messages[-MAX_HISTORY_MESSAGES:],
    }
