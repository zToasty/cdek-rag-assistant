from typing import Any, Literal, TypedDict

from app.domain import Country


Role = Literal["user", "assistant"]


class MessageDict(TypedDict):
    role: Role
    content: str


class SourceDict(TypedDict, total=False):
    file: str
    chunk_id: str | None
    score: float | None


class AgentState(TypedDict, total=False):
    session_id: str
    user_message: str

    # Short-term dialogue memory.
    messages: list[MessageDict]

    # Selected country for the current dialogue.
    country: Country | None

    # Original ambiguous user question, for example:
    # User: "Какие документы нужны?"
    # Bot: "Уточните страну"
    # User: "Для Германии"
    pending_question: str | None

    # Backward-compatible field from previous implementation.
    effective_question: str | None

    # Current standalone question produced by contextualization.
    standalone_question: str | None

    # Previous standalone question.
    # Used to preserve topic when user writes:
    # "А для Германии?", "А налог?", "А сроки?"
    last_standalone_question: str | None

    answer: str
    sources: list[SourceDict]
    needs_clarification: bool


AgentStateUpdate = dict[str, Any]
