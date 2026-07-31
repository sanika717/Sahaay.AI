from .base_provider import BaseProvider


class AzureProvider(BaseProvider):
    async def extract(self, prompt: str) -> dict:
        raise NotImplementedError("Azure provider is not implemented yet")
