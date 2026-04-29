import logging

from fastapi import APIRouter, HTTPException

from app.config import get_settings
from app.graph.builder import build_agent_graph
from app.llm.factory import create_llm_client
from app.rag.retriever import VectorRetriever
from app.schemas import ChatRequest, ChatResponse, Source

router = APIRouter(tags=["chat"])
logger = logging.getLogger(__name__)

settings = get_settings()

retriever = VectorRetriever.from_data_dir(
    data_dir=settings.data_dir,
    persist_dir=settings.storage_dir / "chroma",
    embedding_model_name=settings.embedding_model,
    min_score=settings.retrieval_min_score,
)

llm_client = create_llm_client(settings)

agent_graph = build_agent_graph(
    retriever=retriever,
    llm_client=llm_client,
)


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    try:
        result = await agent_graph.ainvoke(
            {
                "session_id": request.session_id,
                "user_message": request.message,
            },
            config={
                "configurable": {
                    "thread_id": request.session_id,
                }
            },
        )
    except Exception:
        logger.exception(
            "chat_request_failed session_id=%s",
            request.session_id,
        )
        raise HTTPException(
            status_code=500,
            detail="Failed to process chat request.",
        ) from None

    return ChatResponse(
        answer=result.get("answer", "Не удалось сформировать ответ."),
        sources=[Source(**source) for source in result.get("sources", [])],
        needs_clarification=result.get("needs_clarification", False),
    )
