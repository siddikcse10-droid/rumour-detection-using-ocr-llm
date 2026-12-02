"""FastAPI entry point for the rumour detection project."""

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from backend.app.services.analysis import create_unverified_result
from backend.app.services.ocr import (
    OCRConfigurationError,
    OCRProcessingError,
    extract_text_from_image_bytes,
)

MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}

app = FastAPI(
    title="Rumour Detection API",
    description="An educational API for OCR-assisted analysis of potentially misleading claims.",
    version="0.3.0",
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
    """Extract text from a supported image; this endpoint does not fact-check it."""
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
    return {
        "filename": file.filename or "uploaded-image",
        "extracted_text": extracted_text,
        "status": "completed" if extracted_text else "no_text_found",
    }


@app.post("/api/v1/analyze", tags=["analysis"])
async def analyze_claim(request: AnalyzeRequest) -> dict[str, str]:
    """Return an explicitly unverified result until evidence-backed analysis is added."""
    try:
        return create_unverified_result(request.text)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
