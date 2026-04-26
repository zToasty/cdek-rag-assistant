from fastapi import APIRouter

from app.config import get_settings
from app.graph.builder import build_agent_graph
from app.rag.retriever import VectorRetriever
from app.schemas import ChatRequest, ChatResponse, Source


router = APIRouter(tags=["chat"])

settings = get_settings()

retriever = VectorRetriever.from_data_dir(
    data_dir=settings.data_dir,
    persist_dir=settings.storage_dir / "chroma",
    embedding_model_name=settings.embedding_model,
)
agent_graph = build_agent_graph(retriever)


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