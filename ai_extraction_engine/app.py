from fastapi import FastAPI
from .api.routes import router
from .config import settings
from .utils.logger import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title="AI Extraction Engine",
    version="1.0.0",
    description="Independent AI-powered document extraction microservice.",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(router, prefix="/api/v1")


@app.get("/")
async def root() -> dict[str, str]:
    return {
        "status": "ok",
        "engine": "AI Extraction Engine",
        "message": "Use /api/v1/extract for document extraction or /health for readiness.",
    }


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "engine": "AI Extraction Engine"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=False)
