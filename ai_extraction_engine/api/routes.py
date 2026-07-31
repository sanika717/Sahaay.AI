from fastapi import APIRouter, Depends, HTTPException

from .dependencies import get_extraction_service
from ..models.request_models import ExtractionRequest
from ..models.response_models import ExtractionResponse
from ..services.extraction_service import ExtractionService
from ..utils.exceptions import AIExtractionError

router = APIRouter()


@router.post("/extract", response_model=ExtractionResponse, tags=["Extraction"])
async def extract_documents(
    request: ExtractionRequest,
    service: ExtractionService = Depends(get_extraction_service),
) -> ExtractionResponse:
    try:
        fields = await service.extract(request.applicant_id, [document.model_dump() for document in request.documents])
        return ExtractionResponse(
            status="success",
            provider="Gemini" if service.provider.__class__.__name__ == "GeminiProvider" else service.provider.__class__.__name__,
            fields=fields,
        )
    except AIExtractionError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
