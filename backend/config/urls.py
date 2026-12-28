"""
Main URL list for the LeafGuard AI backend.

All API addresses start with /api/. Each app adds its own addresses in its
urls.py file (for example accounts/urls.py for registration and login).
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from aimodel.api import ModelInfoView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("core.urls")),
    path("api/auth/", include("accounts.urls")),
    path("api/admin/", include("accounts.admin_urls")),
    path("api/", include("farms.urls")),
    path("api/", include("scans.urls")),
    path("api/", include("reviews.urls")),
    path("api/model/", ModelInfoView.as_view(), name="model-info"),
]

# Serve uploaded images while developing on a laptop.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
