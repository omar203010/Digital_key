"""Project-level URL configuration."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from digital_key_platform.core.views import generate_final_pass

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("dashboard.urls", namespace="dashboard")),
    path("units/", include("units.urls", namespace="units")),
    path("reservations/", include("reservations.urls", namespace="reservations")),
    path("access/", include("access.urls", namespace="access")),
    path("wallets/", include("wallets.urls", namespace="wallets")),
    path("api/", include("api.urls")),
    path("final-pass/", generate_final_pass, name="wallets-final-pass"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
