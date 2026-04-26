from typing import Any, TypedDict

from app.domain import Country


class SourceDict(TypedDict, total=False):
    file: str
    chunk_id: str | None
    score: float | None


class AgentState(TypedDict, total=False):
    user_message: str

    country: Country | None

    # Original ambiguous question, for example:
    pending_question: str | None

    # Question that should be answered after country resolution.
    effective_question: str | None

    answer: str
    sources: list[SourceDict]
    needs_clarification: bool

AgentStateUpdate = dict[str, Any]