# Security and Release Checklist

This is a learning-stage project. Complete this checklist before exposing it to public users.

## Implemented baseline controls

- Image endpoint accepts only PNG, JPEG, and WEBP MIME types.
- Image request body is capped at 5 MB.
- Pillow attempts to decode and verify the uploaded image before OCR.
- Claim text is limited to 5,000 characters by request validation.
- Analysis history endpoint limits results to 1–100 rows.
- Frontend/backend CORS is restricted to local Vite origins.
- No LLM key or other secret is committed in the repository.

## Known gaps before production

- MIME type is supplied by the client; add content-signature validation and malware scanning for production.
- Add authentication and per-user authorization before storing personal claim history.
- Add rate limiting, request timeouts, structured logging, and abuse monitoring.
- Configure production CORS explicitly; do not broaden origins to wildcard.
- Add database migrations and backups; SQLite is for local development, not a multi-instance deployment.
- Add retention/deletion controls for uploaded content and user history.
- Add source retrieval, source quality checks, citations, and human review before making any factual verdict.
- Pin and regularly audit dependencies; protect CI and deployment secrets.

## Release acceptance

- [ ] GitHub Actions backend tests pass.
- [ ] GitHub Actions frontend build passes.
- [ ] OCR tested with representative clear, blurry, rotated, and unsupported images.
- [ ] End-to-end test performed locally with Tesseract installed.
- [ ] No secrets or private test data are present in Git history.
- [ ] README setup steps verified on a clean Windows environment.
