# InvoiceHub 3.0 Release Candidate

This release provides a single-origin Django application, PostgreSQL, Redis, Celery worker/beat, organization isolation, server-side GST calculations, payment validation, audit logging, health checks, API documentation, Docker Compose, Azure configuration, demo data, and CI tests.

## One-command local start
1. Install Docker Desktop.
2. Run `docker compose up --build`.
3. In another terminal run `docker compose exec backend python manage.py seed_demo`.
4. Open http://localhost:8000.

The checked-in `.env` contains development-only credentials so the project starts without edits. Replace every secret before public deployment.
