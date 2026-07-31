from pydantic import BaseModel, Field
from .field_models import ExtractedField


class ExtractionResponse(BaseModel):
    status: str = Field(default="success")
    provider: str
    engine: str = "AI Extraction Engine"
    fields: list[ExtractedField]
