from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ExtractionRequest(BaseModel):
    document_id: str = Field(..., description="Unique ID supplied by the client")
    text: str = Field(..., description="Raw text or document content to extract from")
    schema: Dict[str, Any] = Field(..., description="Extraction schema defining the expected fields")
    source: Optional[str] = Field(None, description="Optional source metadata")


class ExtractionResponse(BaseModel):
    document_id: str
    extracted: Dict[str, Any]
    confidence: float
    provider_name: str
    metrics: Dict[str, Any]


class DocumentCreateRequest(BaseModel):
    title: str
    source: Optional[str]
    content: str


class DocumentResponse(BaseModel):
    id: int
    title: str
    source: Optional[str]
    content_hash: str
    created_at: datetime
    updated_at: datetime


class PortalInfo(BaseModel):
    id: str
    name: str
    description: str
    url: str


class PortalConfirmRequest(BaseModel):
    portal_id: str
    permission_given: bool = True
    user_note: Optional[str] = None
    api_key: Optional[str] = None


class PortalConfirmResponse(BaseModel):
    portal_id: str
    redirect_url: str
    message: str


class EvaluationRequest(BaseModel):
    document_id: str
    predicted: Dict[str, Any]
    ground_truth: Dict[str, Any]


class EvaluationResponse(BaseModel):
    document_id: str
    precision: float
    recall: float
    f1: float
    details: Dict[str, Any]


class RAGQueryRequest(BaseModel):
    query: str
    top_k: int = Field(3, ge=1, le=10)


class RAGDocument(BaseModel):
    document_id: int
    title: str
    source: Optional[str]
    score: float
    snippet: Optional[str]


class RAGResponse(BaseModel):
    query: str
    results: List[RAGDocument]
