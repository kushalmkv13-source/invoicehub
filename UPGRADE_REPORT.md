# InvoiceHub 2.0 upgrade report
Implemented: PostgreSQL-only configuration, single-origin frontend support, organization tenancy and roles, invoice line calculations on the server, concurrency-safe invoice numbering, seven invoice statuses, partial payments, credit notes, expenses/vendors, stock movements, JWT rotation/blacklisting, rate limiting, Swagger/ReDoc, Redis/Celery services, Docker Compose, CI security/test pipeline, production security headers, health endpoint and Azure App Service configuration.

Important: existing MySQL data must be exported from the old project before migration and imported through a controlled data-migration script. Never point the upgraded schema directly at the old MySQL database.
