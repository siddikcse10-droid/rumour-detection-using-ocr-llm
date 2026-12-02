"""Initial API entry point for the rumour detection project."""

from fastapi import FastAPI

app = FastAPI(
    title="Rumour Detection API",
    description=(
        "An educational API for a future OCR and LLM-assisted "
        "rumour-analysis workflow."
    ),
    version="0.1.0",
)


@app.get("/", tags=["general"])
async def root() -> dict[str, str]:
    """Return a basic service welcome message."""
    return {
        "message": "Rumour Detection API",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    """Expose a lightweight liveness check."""
    return {"status": "ok"}
