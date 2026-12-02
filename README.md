# Rumour Detection Using OCR and LLMs

An educational full-stack application exploring OCR and AI-assisted review of potentially misleading or unverified claims.

 > **Current implementation:** FastAPI backend, image OCR, Google Fact Check Tools search integration, optional OpenAI Responses API summary, SQLite history, and React dashboard. The app reports published reviews and never turns an LLM opinion into a definitive true/false verdict.

## Technology

- Python 3.11+, FastAPI, Uvicorn, Pydantic
- Pillow, pytesseract, and Tesseract OCR (system application)
- SQLAlchemy and SQLite
- React 18, Vite, Lucide React
- Pytest

## Run on Windows 11

### 1. Install Tesseract OCR

Install Tesseract OCR for Windows and ensure `tesseract.exe` is available on PATH. If it is not, set `pytesseract.pytesseract.tesseract_cmd` in `backend/app/services/ocr.py` to the installed executable path.

### 2. Configure optional evidence and LLM providers

Copy `.env.example` to `.env` in the repository root. Add a Google Fact Check Tools API key to `GOOGLE_FACT_CHECK_API_KEY` to retrieve published ClaimReview records. Optionally add `OPENAI_API_KEY` to summarize those retrieved records with the OpenAI Responses API. Keep `.env` private and never commit real keys. Without the Google key, claims remain `UNVERIFIED`; without the OpenAI key, the app displays the retrieved review ratings without an AI summary.

### 3. Start the backend

From the repository root in PowerShell:

```powershell
cd backend
python -m venv .venv
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
cd ..
uvicorn backend.app.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

### 4. Start the frontend

Open a second terminal at the repository root:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal (normally http://localhost:5173). The frontend uses `VITE_API_URL` from `.env` if configured; otherwise it connects to http://127.0.0.1:8000.

## API endpoints

- `GET /health` — service health.
- `POST /api/v1/ocr/extract` — upload PNG/JPEG/WEBP (maximum 5 MB) and extract text.
- `POST /api/v1/analyze` — search published fact-check reviews and optionally summarize retrieved records.
- `GET /api/v1/history?limit=20` — list recent saved claims (limit 1–100).

Example analysis request:

```json
{"text":"A sample claim to review"}
```

SQLite data is stored in `rumour_detection.db` in the backend process working directory. Do not upload real private or sensitive content to a public demo.

## Run with Docker

For a containerized local demo, install Docker Desktop and run from the repository root:

```powershell
docker compose up --build -d
```

Open http://localhost:8080. See [deployment instructions](docs/deployment.md) for logs, shutdown, and production limitations.

## Tests

From the repository root, with backend dependencies installed:

```powershell
python -m pytest tests
```

## Responsible use and limitations

OCR can misread text, and LLMs can hallucinate. An AI-generated explanation is not evidence. The analysis service searches published ClaimReview records through Google's Fact Check Tools API. If configured, the OpenAI Responses API summarizes only those retrieved records. No matching review, missing credentials, or provider failure results in `UNVERIFIED`. A published review is not proof; check its date, publisher, exact claim wording, and original source. This tool is for learning and decision support, not authoritative fact-checking.

## Roadmap

- [x] Phase 1: repository scaffold and FastAPI service
- [x] Phase 2: image upload validation and OCR extraction endpoint
- [x] Phase 3: evidence-first claim analysis service with optional LLM summary (provider keys required)
- [x] Phase 4: SQLite database and analysis history
- [x] Phase 5: React dashboard with text input, OCR upload, history, and evidence source links
- [x] Phase 6: API test coverage, CI workflow, security review, and deployment documentation (CI execution and local end-to-end run still need confirmation)
- [x] Phase 7: Docker Compose deployment configuration and portfolio documentation (public production deployment and live demo remain optional follow-up work)
