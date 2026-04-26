from fastapi import APIRouter

from app.schemas import ChatRequest, ChatResponse


router = APIRouter(tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    return ChatResponse(
        answer=(
            "API работает. "
            f"session_id={request.session_id!r}, message={request.message!r}"
        ),
        sources=[],
        needs_clarification=False,
    )