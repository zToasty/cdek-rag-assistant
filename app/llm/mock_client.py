from app.llm.base import LLMClient


class MockLLMClient:
    """
    Offline LLM mock.

    It allows the service to run without API keys or a local LLM provider.
    Real providers can be added via the same LLMClient interface.
    """

    async def generate(self, prompt: str) -> str:
        return (
            "Это тестовый ответ MockLLM. "
            "RAG-контекст найден и передан в слой генерации. "
            "Для реального ответа настройте LLM_PROVIDER=ollama или LLM_PROVIDER=openai."
        )


def create_mock_llm_client() -> LLMClient:
    return MockLLMClient()