# Architecture

## Current backend

- FastAPI exposes health, OCR extraction, and a cautious analysis endpoint.
- OCR uses Pillow to validate/decode images and pytesseract to call the local Tesseract executable.
- Analysis currently returns `UNVERIFIED`; it does not claim that a statement is true or false.

## Request flow

```text
Image upload -> file type/size validation -> image decode -> Tesseract OCR -> extracted text
Text claim   -> request validation -> conservative UNVERIFIED response
```

## Planned next components

- Evidence retrieval and source attribution before any fact-check-style conclusion.
- Optional LLM explanation layer, with model output clearly separated from verified evidence.
- Persistent history and a React dashboard.

## Security and reliability

- Accept only PNG, JPEG, and WEBP MIME types and cap uploads at 5 MB.
- Never commit API keys; use environment variables and an untracked .env file.
- Treat OCR and model output as untrusted input.
- This is not a medical, legal, or authoritative fact-checking system.
