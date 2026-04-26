from app.domain import detect_country, get_country_display_name
from app.graph.state import AgentState


def resolve_country_node(state: AgentState) -> AgentState:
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


def ask_clarification_node(state: AgentState) -> AgentState:
    return {
        "answer": (
            "Уточните, пожалуйста, для какой страны вас интересуют правила "
            "международной стажировки: Германия или Франция?"
        ),
        "sources": [],
        "needs_clarification": True,
    }


def generate_stub_answer_node(state: AgentState) -> AgentState:
    country = state.get("country")
    effective_question = state.get("effective_question")

    if country is None:
        return {
            "answer": (
                "Уточните, пожалуйста, для какой страны вас интересуют правила "
                "международной стажировки: Германия или Франция?"
            ),
            "sources": [],
            "needs_clarification": True,
        }

    country_name = get_country_display_name(country)

    return {
        "answer": (
            f"Страна определена: {country_name}. "
            f"Вопрос для будущего RAG-поиска: {effective_question!r}."
        ),
        "sources": [],
        "needs_clarification": False,
    }