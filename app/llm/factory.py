from app.config import Settings
from app.llm.base import LLMClient
from app.llm.mock_client import create_mock_llm_client
from app.llm.ollama_client import create_ollama_llm_client
from app.llm.openai_client import create_openai_compatible_llm_client


def create_llm_client(settings: Settings) -> LLMClient:
    if settings.llm_provider == "mock":
        return create_mock_llm_client()

    if settings.llm_provider == "ollama":
        return create_ollama_llm_client(
            base_url=settings.ollama_base_url,
            model=settings.ollama_model,
        )

    if settings.llm_provider == "openai":
        if not settings.openai_api_key:
            raise ValueError(
                "OPENAI_API_KEY is required when LLM_PROVIDER=openai"
            )

        return create_openai_compatible_llm_client(
            base_url=settings.openai_base_url,
            api_key=settings.openai_api_key,
            model=settings.openai_model,
        )

    raise ValueError(f"Unsupported LLM provider: {settings.llm_provider!r}")