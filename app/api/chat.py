from fastapi import APIRouter

from app.config import get_settings
from app.graph.builder import build_agent_graph
from app.llm.factory import create_llm_client
from app.rag.retriever import VectorRetriever
from app.schemas import ChatRequest, ChatResponse, Source

router = APIRouter(tags=["chat"])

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