import re

from app.llm.base import LLMClient


class MockLLMClient:
    """
    Offline LLM mock.

    It allows the service to run without API keys or a local LLM provider.
    Real providers can be added via the same LLMClient interface.
    """

    async def generate(self, prompt: str) -> str:
        if "Самостоятельный вопрос:" in prompt and "Текущий вопрос пользователя:" in prompt:
            return self._mock_contextualization(prompt)

        return (
            "Это тестовый ответ MockLLM. "
            "RAG-контекст найден и передан в слой генерации. "
            "Для реального ответа настройте LLM_PROVIDER=ollama или LLM_PROVIDER=openai."
        )

    def _mock_contextualization(self, prompt: str) -> str:
        current_question = self._extract_block(
            prompt,
            start="Текущий вопрос пользователя:",
            end="Самостоятельный вопрос:",
        )

        pending_question = self._extract_block(
            prompt,
            start="Ожидающий уточнения вопрос:",
            end="Выбранная страна:",
        )

        country = self._extract_block(
            prompt,
            start="Выбранная страна:",
            end="Текущий вопрос пользователя:",
        )

        if pending_question and pending_question != "Нет ожидающего уточнения.":
            return f"{pending_question} для страны: {country}"

        if country:
            return f"{current_question} для страны: {country}"

        return current_question

    @staticmethod
    def _extract_block(prompt: str, start: str, end: str) -> str:
        pattern = rf"{re.escape(start)}(.*?){re.escape(end)}"
        match = re.search(pattern, prompt, flags=re.DOTALL)

        if not match:
            return ""

        return match.group(1).strip()


def create_mock_llm_client() -> LLMClient:
    return MockLLMClient()