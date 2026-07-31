class AIExtractionError(Exception):
    """Base exception for extraction engine failures."""


class ProviderError(AIExtractionError):
    """Raised when a provider request fails."""


class InvalidResponseError(AIExtractionError):
    """Raised when the provider returns an invalid structure."""


class RetryExhaustedError(AIExtractionError):
    """Raised after retries are exhausted."""
