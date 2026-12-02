# Local Container Deployment

This repository can be run as two Docker containers: a FastAPI backend with Tesseract OCR and a React frontend served by Nginx. SQLite data is kept in a named Docker volume.

## Requirements

- Docker Desktop installed and running on Windows 11.
- Git and this repository cloned locally.

## Start

Run these commands from the repository root:

```powershell
docker compose up --build -d
docker compose ps
```

Open the dashboard at http://localhost:8080. The API documentation is available directly at http://localhost:8000/docs. The dashboard sends API requests through the Nginx reverse proxy, so browser requests use the same origin.

## Verify and stop

```powershell
# View service logs
docker compose logs -f

# Stop containers (database volume is retained)
docker compose down

# Stop containers and delete local database volume (destructive)
docker compose down -v
```

## Production deployment notes

This Compose configuration is intended for a local portfolio demonstration, not a hardened public production service. Before public hosting, use managed persistent storage or a production database, HTTPS, authentication, rate limiting, strict CORS and upload validation, secret management, backups, monitoring, and a retention policy. Never commit API keys or real personal/medical content. The application can search published ClaimReview records when `GOOGLE_FACT_CHECK_API_KEY` is configured and can optionally summarize retrieved records when `OPENAI_API_KEY` is configured. It does not issue a definitive truth verdict.

## GitHub Actions

The workflow at `.github/workflows/ci.yml` runs backend tests and builds the frontend on pushes and pull requests targeting `main`. Check the repository's **Actions** tab for the actual run result after a push.
