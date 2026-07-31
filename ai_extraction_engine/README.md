# AI Extraction Engine

The AI Extraction Engine is an independent FastAPI microservice dedicated to extracting structured information from OCR text using an LLM provider abstraction.

## Goals
- Accept OCR text and applicant context.
- Build prompts dynamically.
- Call an LLM provider without coupling business logic to a specific vendor.
- Return structured fields with confidence, source document, and reasoning.
- Stay independent from eligibility, approval, UI, and audit workflows.

## Architecture
- API layer: FastAPI routes in `api/`
- Services: extraction orchestration, confidence scoring, prompt building, parsing, retries, and fallback
- Providers: pluggable provider abstraction for Gemini and future vendors
- Models: Pydantic request, response, and field schemas
- Utilities: logging and exception handling

## Folder Structure
```text
ai_extraction_engine/
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── api/
├── services/
├── providers/
├── models/
├── utils/
├── tests/
└── sample_data/
```

## API
### POST /api/v1/extract
Request body:
```json
{
  "applicant_id": "123",
  "documents": [
    {"type": "aadhaar", "text": "OCR extracted text"},
    {"type": "income_certificate", "text": "OCR extracted text"}
  ]
}
```

Response:
```json
{
  "status": "success",
  "provider": "Gemini",
  "engine": "AI Extraction Engine",
  "fields": [
    {
      "field": "Applicant Name",
      "value": "Ramesh Patil",
      "confidence": 0.98,
      "confidence_level": "High",
      "source_document": "Aadhaar",
      "reason": "Clearly visible and matched OCR."
    }
  ]
}
```

## Provider Architecture
The service uses the provider pattern so the extraction logic never depends on Gemini directly. The base class is in `providers/base_provider.py` and can be implemented for OpenAI, Claude, Azure OpenAI, Ollama, or any future provider.

## Configuration
Set environment variables before running:
```bash
export GEMINI_API_KEY=your_key
export GEMINI_MODEL=gemini-2.0-flash
export REQUEST_TIMEOUT_SECONDS=30
export MAX_RETRIES=3
```

## Running Locally
```bash
cd ai_extraction_engine
pip install -r requirements.txt
uvicorn app:app --reload
```

## Testing
```bash
pytest -q
```

## Integration Notes
This module is intentionally decoupled from frontend, authentication, eligibility checks, and approval workflows. Other modules can integrate with it through the documented REST API and Pydantic models.
