"""FastAPI entry point for the rumour detection project."""

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db.session import Base, engine, get_db
from backend.app.models.analysis import AnalysisRecord
from backend.app.services.fact_check import analyze_claim_with_evidence
from backend.app.services.ocr import OCRConfigurationError, OCRProcessingError, extract_text_from_image_bytes

MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Rumour Detection API",
    description="An educational API for OCR-assisted analysis of potentially misleading claims.",
    version="0.4.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class AnalyzeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000, description="Claim text to assess")


@app.get("/", tags=["general"])
async def root() -> dict[str, str]:
    return {"message": "Rumour Detection API", "docs": "/docs", "health": "/health"}


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/v1/ocr/extract", tags=["OCR"])
async def extract_image_text(file: UploadFile = File(...)) -> dict[str, str]:
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=415, detail="Unsupported image type. Upload PNG, JPEG, or WEBP.")
    image_bytes = await file.read(MAX_IMAGE_SIZE_BYTES + 1)
    await file.close()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    if len(image_bytes) > MAX_IMAGE_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="Image is too large. Maximum size is 5 MB.")
    try:
        extracted_text = extract_text_from_image_bytes(image_bytes)
    except OCRProcessingError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except OCRConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return {"filename": file.filename or "uploaded-image", "extracted_text": extracted_text,
            "status": "completed" if extracted_text else "no_text_found"}


@app.post("/api/v1/analyze", tags=["analysis"])
async def analyze_claim(request: AnalyzeRequest, db: Session = Depends(get_db)) -> dict:
    """Retrieve published fact-check reviews and optionally summarize them with an LLM."""
    try:
        result = await analyze_claim_with_evidence(request.text)
    except Exception as exc:
        # Do not expose provider details or secrets to API clients.
        raise HTTPException(status_code=502, detail="Claim analysis service is temporarily unavailable.") from exc
    record = AnalysisRecord(
        claim_text=request.text,
        label=result["label"],
        explanation=result["explanation"],
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return {"id": record.id, **result, "created_at": record.created_at.isoformat()}


@app.get("/api/v1/history", tags=["analysis"])
async def get_analysis_history(limit: int = 20, db: Session = Depends(get_db)) -> list[dict]:
    """Return recent analysis records, newest first."""
    if limit < 1 or limit > 100:
        raise HTTPException(status_code=422, detail="limit must be between 1 and 100")
    records = db.scalars(
        select(AnalysisRecord).order_by(AnalysisRecord.created_at.desc()).limit(limit)
    ).all()
    return [
        {"id": item.id, "claim_text": item.claim_text, "label": item.label,
         "explanation": item.explanation, "created_at": item.created_at.isoformat()}
        for item in records
    ]
