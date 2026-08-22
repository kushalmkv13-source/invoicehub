from pathlib import Path

from django.conf import settings
from django.contrib import admin
from django.db import connection
from django.http import FileResponse, JsonResponse, Http404
from django.urls import include, path, re_path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)


FRONTEND_DIR = Path(settings.BASE_DIR) / "frontend"
ASSETS_DIR = FRONTEND_DIR / "assets"


def health(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        cursor.fetchone()

    return JsonResponse({
        "status": "ok",
        "database": "postgresql",
        "version": "3.0.0",
    })


def frontend_page(request, page="index.html"):
    safe_name = Path(page).name

    if not safe_name.endswith(".html"):
        raise Http404

    target = FRONTEND_DIR / safe_name

    if not target.exists() or not target.is_file():
        raise Http404

    return FileResponse(
        target.open("rb"),
        content_type="text/html; charset=utf-8",
    )


def frontend_asset(request, asset_path):
    # Prevent directory traversal
    requested_path = Path(asset_path)

    if requested_path.is_absolute() or ".." in requested_path.parts:
        raise Http404

    target = ASSETS_DIR / requested_path

    if not target.exists() or not target.is_file():
        raise Http404

    # Basic content-type detection
    suffix = target.suffix.lower()

    content_types = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".svg": "image/svg+xml",
        ".webp": "image/webp",
        ".ico": "image/x-icon",
        ".css": "text/css",
        ".js": "application/javascript",
        ".json": "application/json",
        ".woff": "font/woff",
        ".woff2": "font/woff2",
        ".ttf": "font/ttf",
    }

    content_type = content_types.get(
        suffix,
        "application/octet-stream",
    )

    return FileResponse(
        target.open("rb"),
        content_type=content_type,
    )

def frontend_static(request, file_name):
    safe_name = Path(file_name).name

    if safe_name != file_name:
        raise Http404

    target = FRONTEND_DIR / safe_name

    if not target.exists() or not target.is_file():
        raise Http404

    content_types = {
        ".css": "text/css",
        ".js": "application/javascript",
    }

    content_type = content_types.get(
        target.suffix.lower(),
        "application/octet-stream",
    )

    return FileResponse(
        target.open("rb"),
        content_type=content_type,
    )
urlpatterns = [
    path("admin/", admin.site.urls),

    path("health/", health),

    path(
        "api/schema/",
        SpectacularAPIView.as_view(),
        name="schema",
    ),

    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),

    path(
        "api/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),

    # API v1
    path("api/v1/", include("authentication.urls")),
    path("api/v1/", include("accounts.urls")),
    path(
        "api/v1/organizations/",
        include("organizations.urls"),
    ),
    path(
        "api/v1/customers/",
        include("customers.urls"),
    ),
    path(
        "api/v1/products/",
        include("products.urls"),
    ),
    path(
        "api/v1/invoices/",
        include("invoices.urls"),
    ),
    path(
        "api/v1/payments/",
        include("payments.urls"),
    ),
    path(
        "api/v1/expenses/",
        include("expenses.urls"),
    ),
    path(
        "api/v1/reports/",
        include("reports.urls"),
    ),
    path(
        "api/v1/dashboard/",
        include("dashboard.urls"),
    ),

    # Legacy API
    path("api/", include("authentication.urls")),
    path("api/", include("accounts.urls")),
    path(
        "api/customers/",
        include("customers.urls"),
    ),
    path(
        "api/products/",
        include("products.urls"),
    ),
    path(
        "api/invoices/",
        include("invoices.urls"),
    ),
    path(
        "api/payments/",
        include("payments.urls"),
    ),
    path(
        "api/expenses/",
        include("expenses.urls"),
    ),
    path(
        "api/reports/",
        include("reports.urls"),
    ),
    path(
        "api/dashboard/",
        include("dashboard.urls"),
    ),

    # Frontend assets
    re_path(
        r"^assets/(?P<asset_path>.+)$",
        frontend_asset,
        name="frontend-asset",
    ),
# Frontend CSS and JavaScript
re_path(
    r"^(?P<file_name>[A-Za-z0-9_-]+\.(?:css|js))$",
    frontend_static,
    name="frontend-static",
),
    # Frontend HTML pages
    path(
        "",
        frontend_page,
        name="home",
    ),

    re_path(
        r"^(?P<page>[A-Za-z0-9_-]+\.html)$",
        frontend_page,
        name="frontend-page",
    ),
]