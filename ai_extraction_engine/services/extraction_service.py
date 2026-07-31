from typing import Any

from ..providers.base_provider import BaseProvider
from .confidence_service import ConfidenceService
from .fallback_service import FallbackService
from .parser_service import ParserService
from .prompt_builder import PromptBuilder
from .retry_service import RetryService
from ..utils.exceptions import AIExtractionError, InvalidResponseError, ProviderError, RetryExhaustedError
from ..utils.logger import get_logger

logger = get_logger(__name__)


class ExtractionService:
    """Coordinates prompt building, provider execution, parsing, retries, and fallback."""

    def __init__(
        self,
        provider: BaseProvider,
        prompt_builder: PromptBuilder | None = None,
        parser_service: ParserService | None = None,
        confidence_service: ConfidenceService | None = None,
        retry_service: RetryService | None = None,
        fallback_service: FallbackService | None = None,
    ) -> None:
        self.provider = provider
        self.prompt_builder = prompt_builder or PromptBuilder()
        self.parser_service = parser_service or ParserService()
        self.confidence_service = confidence_service or ConfidenceService()
        self.retry_service = retry_service or RetryService()
        self.fallback_service = fallback_service or FallbackService(self.confidence_service)

    async def extract(self, applicant_id: str, documents: list[dict[str, Any]]) -> list[dict[str, Any]]:
        prompt = self.prompt_builder.build_prompt(documents, applicant_id)

        async def _call_provider() -> dict[str, Any]:
            return await self.provider.extract(prompt)

        try:
            payload = await self.retry_service.execute(_call_provider)
            if not isinstance(payload, dict):
                raise InvalidResponseError("Provider returned a non-object payload")
            source_document = documents[0].get("type", "Unknown") if documents else "Unknown"
            fields = self.parser_service.parse(payload, source_document, self.confidence_service)
            return [field.model_dump() for field in fields]
        except (RetryExhaustedError, ProviderError, InvalidResponseError) as exc:
            logger.warning("Extraction failed; returning manual review output: %s", exc)
            fields = self.fallback_service.build_manual_review_response(documents, applicant_id)
            return [field.model_dump() for field in fields]
        except Exception as exc:  # pragma: no cover - defensive
            logger.exception("Unexpected extraction failure")
            raise AIExtractionError("Unexpected failure during extraction") from exc
