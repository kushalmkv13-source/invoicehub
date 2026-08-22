# Production checklist
- Store secrets in Azure App Service settings or Key Vault.
- Use Azure Database for PostgreSQL Flexible Server with TLS.
- Use Azure Cache for Redis for Celery.
- Use Azure Blob Storage for user uploads in production.
- Configure a verified email provider.
- Set DEBUG=False, exact ALLOWED_HOSTS and CSRF_TRUSTED_ORIGINS.
- Run migrations before switching traffic.
- Enable Application Insights, alerts and PostgreSQL backups.
- Change all sample passwords before deployment.
