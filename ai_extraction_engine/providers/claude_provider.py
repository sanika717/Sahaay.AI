from .base_provider import BaseProvider


class ClaudeProvider(BaseProvider):
    async def extract(self, prompt: str) -> dict:
        raise NotImplementedError("Claude provider is not implemented yet")
