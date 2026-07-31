from .base_provider import BaseProvider


class OpenAIProvider(BaseProvider):
    async def extract(self, prompt: str) -> dict:
        raise NotImplementedError("OpenAI provider is not implemented yet")
