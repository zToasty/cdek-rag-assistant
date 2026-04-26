from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(
        default="default",
        min_length=1,
        description="Conversation/session identifier for keeping dialogue context."
    )
    message: str = Field(
        min_length=1,
        description="User message."
    )


class Source(BaseModel):
    file: str
    chunk_id: str | None = None
    score: float | None = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source] = Field(default_factory=list)
    needs_clarification: bool = False