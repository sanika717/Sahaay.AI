from pydantic import BaseModel, Field


class DocumentInput(BaseModel):
    type: str = Field(..., min_length=1, description="Type of the source document")
    text: str = Field(..., min_length=1, description="OCR extracted text for the document")


class ExtractionRequest(BaseModel):
    applicant_id: str = Field(..., min_length=1, description="Applicant identifier")
    documents: list[DocumentInput] = Field(..., min_length=1, description="Documents to extract from")
