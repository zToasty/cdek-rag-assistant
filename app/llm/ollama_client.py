import httpx
from app.llm.base import LLMClient


class OllamaLLMClient:
    def __init__(
            self,
            base_url: str,
            model: str,
            timeout_seconds: float = 120.0,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._timeout_seconds = timeout_seconds

    async def generate(self, prompt: str) -> str:
        url = f"{self._base_url}/api/chat"

        payload = {
            "model": self._model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            "stream": False,
            "options": {
                "temperature": 0.1,
            },
        }

        async with httpx.AsyncClient(timeout=self._timeout_seconds) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()


        data = response.json()

        try:
            return data["message"]["content"].strip()
        except KeyError as error:
            raise RuntimeError(f"Unexpected Ollama response format: {data}") from error


def create_ollama_llm_client(
        base_url: str,
        model: str,
) -> LLMClient:
    return OllamaLLMClient(
        base_url=base_url,
        model=model,
    )