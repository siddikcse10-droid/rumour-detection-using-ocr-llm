# Architecture

## Phase 1 architecture

The first phase intentionally keeps the application small:

```text
Client / API docs
       |
       v
FastAPI application
       |
       +---- GET /health
       +---- GET /
```

## Planned analysis flow

```text
Image upload
    |
    v
Input validation
    |
    v
OCR text extraction
    |
    v
Claim analysis service (LLM adapter)
    |
    v
Structured result + explanation + uncertainty
    |
    v
Web dashboard
```

## Design principles

- Keep OCR, claim analysis, and API routing in separate modules as the project grows.
- Keep provider credentials in environment variables; never commit API keys.
- Validate file type and size before processing uploads.
- Treat model output as fallible and communicate uncertainty.
- Add tests at each phase before expanding the implementation.

The OCR, LLM, and dashboard boxes are planned components, not implemented in Phase 1.
