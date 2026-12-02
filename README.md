# Rumour Detection Using OCR and LLMs

An educational application exploring OCR and AI-assisted analysis of potentially misleading or unverified claims.

> **Current status:** Backend scaffold, image-to-text OCR endpoint, and a conservative analysis response are implemented. The analysis endpoint deliberately returns `UNVERIFIED` until evidence retrieval and validation are implemented.

## Technology

- Python 3.11+
- FastAPI, Uvicorn, Pydantic
- Pillow and pytesseract
- Tesseract OCR (system application; must be installed separately)
- Pytest
- React dashboard and evidence-backed LLM integration (planned)

## Setup on Windows 11

1. Install Python 3.11 or newer.
2. Install Tesseract OCR for Windows and ensure `tesseract.exe` is on PATH. If it is not, configure `pytesseract.pytesseract.tesseract_cmd` in the OCR service to its installed path.
3. From the repository root:

```powershell
cd backend
python -m venv .venv
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
uvicorn backend.app.main:app --reload
```

If running Uvicorn from inside `backend`, use `uvicorn app.main:app --reload` instead.

Open http://127.0.0.1:8000/docs for interactive API documentation.

## API endpoints

- `GET /health` — service health.
- `POST /api/v1/ocr/extract` — upload PNG/JPEG/WEBP (maximum 5 MB) and extract text.
- `POST /api/v1/analyze` — return a cautious `UNVERIFIED` result for supplied text.

Example analysis request:

```json
{"text":"A sample claim to review"}
```

## Tests

From the repository root, install dependencies and run:

```powershell
python -m pytest tests
```

## Responsible use

OCR can misread text, and language models can hallucinate. An AI-generated explanation is not evidence. Do not label claims true or false without checking reliable, attributable sources. This tool is for learning and decision support, not authoritative fact-checking.

## Roadmap

- [x] Phase 1: repository scaffold and FastAPI service
- [x] Phase 2: image upload validation and OCR extraction endpoint
- [x] Phase 3: conservative analysis API contract (evidence-backed classification remains pending)
- [ ] Phase 4: database and analysis history
- [ ] Phase 5: React dashboard
- [ ] Phase 6: integration tests, security review, and deployment documentation
- [ ] Phase 7: final portfolio polish
