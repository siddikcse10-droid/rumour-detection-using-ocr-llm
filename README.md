# Rumour Detection Using OCR and LLMs

An educational AI project that explores how text extracted from images can be analyzed for potentially misleading or unverified claims.

> **Current status:** Phase 1 — repository scaffold and FastAPI health-check API. OCR, LLM analysis, classification, and the frontend are planned for later phases.

## Planned workflow

1. Upload an image containing a claim.
2. Extract text with OCR (Tesseract).
3. Analyze the extracted text with an LLM-backed analysis module.
4. Return an explainable result with evidence and uncertainty.
5. Display the result in a web dashboard.

## Planned technology

- Python 3.11+
- FastAPI and Uvicorn
- Tesseract OCR / pytesseract
- LLM provider integration (to be selected and configured securely)
- React frontend (later phase)
- Pytest

## Phase 1: run the API

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:
- API health: http://127.0.0.1:8000/health
- Interactive API docs: http://127.0.0.1:8000/docs

## Repository structure

```text
rumour-detection-using-ocr-llm/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   └── main.py
│   └── requirements.txt
├── docs/
│   └── architecture.md
├── tests/
│   └── test_health.py
├── .gitignore
└── README.md
```

## Responsible-use note

This project is a decision-support and learning tool, not an authoritative fact-checker. An LLM can make mistakes. A result must not be presented as proof that a claim is true or false; users should verify important claims against reliable sources. Avoid uploading private or sensitive images.

## Roadmap

- [x] Phase 1: project scaffold and API health check
- [ ] Phase 2: image upload validation and OCR extraction
- [ ] Phase 3: analysis interface and explainable output schema
- [ ] Phase 4: LLM provider adapter and safe configuration
- [ ] Phase 5: frontend dashboard
- [ ] Phase 6: tests, security review, and documentation
