from app.config import Settings
from app.llm.base import LLMClient
from app.llm.mock_client import create_mock_llm_client


def create_llm_client(settings: Settings) -> LLMClient:
    if settings.llm_provider == "mock":
        return create_mock_llm_client()

    raise ValueError(
        f"Unsupported LLM provider: {settings.llm_provider!r}. "
        "Currently only 'mock' is implemented."
    )