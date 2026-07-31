from .base_provider import BaseProvider


class OllamaProvider(BaseProvider):
    async def extract(self, prompt: str) -> dict:
        raise NotImplementedError("Ollama provider is not implemented yet")
