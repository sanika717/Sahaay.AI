from ..models.field_models import ExtractedField


class ConfidenceService:
    """Assigns confidence scores and levels to extracted values."""

    def score(self, value: str | None, reason: str, source_document: str) -> tuple[float, str]:
        if value is None:
            return 0.0, "Low"
        if not reason:
            return 0.5, "Medium"
        if source_document and len(value.strip()) > 0:
            return 0.95, "High"
        return 0.6, "Medium"

    def build_field(self, field_name: str, value: str | None, source_document: str, reason: str) -> ExtractedField:
        confidence, confidence_level = self.score(value, reason, source_document)
        return ExtractedField(
            field=field_name,
            value=value,
            confidence=confidence,
            confidence_level=confidence_level,
            source_document=source_document,
            reason=reason,
        )
