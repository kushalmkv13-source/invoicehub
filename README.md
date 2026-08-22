# InvoiceHub 2.0 — PostgreSQL, Docker and Azure ready

## Run with Docker
```bash
cp .env.example .env
docker compose up --build
```
Open http://localhost:8000 and API docs at http://localhost:8000/api/docs/.

## Run without Docker
Install PostgreSQL 16, create `smartbill_db`, copy `.env.example` to `.env`, change `DATABASE_URL` host to `127.0.0.1`, then:
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate --run-syncdb
python manage.py createsuperuser
python manage.py runserver
```

## Containers
`db`, `redis`, `backend`, `celery-worker`, and `celery-beat`.

## Azure
Deploy Django to Azure App Service, PostgreSQL to Flexible Server, and Redis to Azure Cache for Redis. Set `DATABASE_URL`, `REDIS_URL`, `DJANGO_SECRET_KEY`, `ALLOWED_HOSTS`, and `CSRF_TRUSTED_ORIGINS` as App Service settings. Use `./entrypoint.sh` as the startup command.
