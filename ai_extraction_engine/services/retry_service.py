from typing import Callable, TypeVar

from ..utils.exceptions import ProviderError, RetryExhaustedError

T = TypeVar("T")


class RetryService:
    """Retries provider calls with exponential backoff."""

    def __init__(self, max_retries: int = 3) -> None:
        self.max_retries = max_retries

    async def execute(self, operation: Callable[[], T], *, retries: int | None = None) -> T:
        attempts = retries if retries is not None else self.max_retries
        last_error: Exception | None = None
        for attempt in range(attempts):
            try:
                return await operation()
            except ProviderError as exc:
                last_error = exc
                if attempt == attempts - 1:
                    break
        raise RetryExhaustedError(str(last_error or "Retry attempts exhausted"))
