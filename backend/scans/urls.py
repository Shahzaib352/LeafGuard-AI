from django.urls import path

from . import views

urlpatterns = [
    path("scans/", views.ScanListCreateView.as_view(), name="scan-list"),
    path("scans/<int:pk>/", views.ScanDetailView.as_view(), name="scan-detail"),
]
