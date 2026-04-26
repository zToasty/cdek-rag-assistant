from fastapi import APIRouter

from app.graph.builder import build_agent_graph
from app.schemas import ChatRequest, ChatResponse, Source


router = APIRouter(tags=["chat"])

agent_graph = build_agent_graph()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    result = await agent_graph.ainvoke(
        {
            "user_message": request.message,
        },
        config={
            "configurable": {
                "thread_id": request.session_id,
            }
        },
    )

    return ChatResponse(
        answer=result.get("answer", "Не удалось сформировать ответ."),
        sources=[Source(**source) for source in result.get("sources", [])],
        needs_clarification=result.get("needs_clarification", False),
    )