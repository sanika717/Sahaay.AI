from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from ..models.schemas import (
    ExtractionRequest,
    ExtractionResponse,
    DocumentCreateRequest,
    DocumentResponse,
    PortalConfirmRequest,
    PortalConfirmResponse,
    PortalInfo,
    EvaluationRequest,
    EvaluationResponse,
    RAGQueryRequest,
    RAGResponse,
    RAGDocument,
)
from ..services.provider_client import OpenAIProvider, ProviderError
from ..services.extraction_service import ExtractionService
from ..services.evaluation import compute_precision_recall_f1
from ..services.rag import retrieve_documents
from ..db.session import AsyncSessionLocal
from ..db.models import Document, PortalEvent
from ..utils.crypto import encrypt_text, compute_document_hash
from ..utils.security import detect_prompt_injection
from ..core.config import settings

router = APIRouter()


async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session


PORTAL_LIST = [
    {
        "id": "gov-banking-a",
        "name": "Government Banking Portal A",
        "description": "Official banking services, account verification, and public financial workflows.",
        "url": "https://www.example.gov/banking-a",
    },
    {
        "id": "gov-banking-b",
        "name": "Government Banking Portal B",
        "description": "Secure official portal for government-backed loans and banking assistance.",
        "url": "https://www.example.gov/banking-b",
    },
    {
        "id": "gov-support",
        "name": "Government Support Portal",
        "description": "Government compliance, benefit, and public banking resource center.",
        "url": "https://www.example.gov/banking-support",
    },
]


@router.post("/extract", response_model=ExtractionResponse)
async def extract_data(payload: ExtractionRequest, db: AsyncSession = Depends(get_db)):
    provider = OpenAIProvider(settings.openai_api_key)
    extraction = ExtractionService(provider)
    try:
        result = await extraction.extract(payload.text, payload.schema)
    except ProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc))

    encrypted_payload = encrypt_text(settings.encryption_key or settings.secret_key, payload.text)
    content_hash = compute_document_hash(payload.text)

    doc = Document(
        title=payload.document_id,
        source=payload.source,
        content_hash=content_hash,
        encrypted_payload=encrypted_payload,
        provider_name=provider.name,
        confidence=result.get("confidence", 0.0),
        extraction_result=str(result.get("extracted", {})),
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)

    metrics = {
        "provider_calls": 1,
        "confidence": result.get("confidence", 0.0),
        "fallback_used": "errors" in result,
    }

    return ExtractionResponse(
        document_id=payload.document_id,
        extracted=result.get("extracted", {}),
        confidence=result.get("confidence", 0.0),
        provider_name=provider.name,
        metrics=metrics,
    )


@router.post("/documents", response_model=DocumentResponse)
async def create_document(request: DocumentCreateRequest, db: AsyncSession = Depends(get_db)):
    if detect_prompt_injection(request.content):
        raise HTTPException(status_code=400, detail="Potential prompt injection detected in document content")

    encrypted_payload = encrypt_text(settings.encryption_key or settings.secret_key, request.content)
    content_hash = compute_document_hash(request.content)

    document = Document(
        title=request.title,
        source=request.source,
        content_hash=content_hash,
        encrypted_payload=encrypted_payload,
    )
    db.add(document)
    await db.commit()
    await db.refresh(document)
    return document


@router.get("/portals", response_model=list[PortalInfo])
async def list_portals():
    return [PortalInfo(**portal) for portal in PORTAL_LIST]


@router.post("/portals/confirm", response_model=PortalConfirmResponse)
async def confirm_portal_access(payload: PortalConfirmRequest, db: AsyncSession = Depends(get_db)):
    portal = next((item for item in PORTAL_LIST if item["id"] == payload.portal_id), None)
    if not portal:
        raise HTTPException(status_code=404, detail="Portal not found")
    if not payload.permission_given:
        raise HTTPException(status_code=403, detail="User denied permission to access portal")

    note = payload.user_note
    if not note and payload.api_key:
        note = f"Portal access key provided, stored securely client-side."

    event = PortalEvent(
        portal_id=portal["id"],
        portal_name=portal["name"],
        action="redirect_confirmed",
        user_note=note,
    )
    db.add(event)
    await db.commit()
    return PortalConfirmResponse(
        portal_id=portal["id"],
        redirect_url=portal["url"],
        message=f"Permission granted for {portal['name']}.",
    )


@router.post("/evaluate", response_model=EvaluationResponse)
async def evaluate_payload(payload: EvaluationRequest):
    metrics = compute_precision_recall_f1(payload.predicted, payload.ground_truth)
    details = {
        "predicted_fields": list(payload.predicted.keys()),
        "ground_truth_fields": list(payload.ground_truth.keys()),
    }
    return EvaluationResponse(document_id=payload.document_id, **metrics, details=details)


@router.post("/rag", response_model=RAGResponse)
async def rag_search(payload: RAGQueryRequest, db: AsyncSession = Depends(get_db)):
    results = await retrieve_documents(db, payload.query, payload.top_k)
    return RAGResponse(query=payload.query, results=[RAGDocument(**result) for result in results])
