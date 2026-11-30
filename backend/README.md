# AlamHost Provisioning Backend (Beta Foundation)

Phase 1 foundation only. This service does **not** run provisioning commands or connect to customer hosts yet.

## Stack
- FastAPI
- SQLite job/audit storage
- Bearer-token API authentication
- Docker Compose deployment

## Setup
1. Copy `.env.example` to `.env`, replace the API token with a long random secret.
2. Run: `docker compose up -d --build`
3. API is available on the configured bind address/port. Do not expose it publicly; proxy through a secured Apache vhost.
4. Open `/health` and `/docs` for basic checks (docs should be disabled in production).

## API
- `GET /health` health status (no auth)
- `GET /api/v1/jobs` list recent jobs
- `POST /api/v1/jobs` create a queued job record (no execution)
- `GET /api/v1/jobs/{job_id}` get job
- `GET /api/v1/audit` recent audit records

Every API route except health requires `Authorization: Bearer <token>`.

This foundation deliberately has no shell execution, SSH, RouterOS, or deploy handlers.
