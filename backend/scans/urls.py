from django.urls import path

from . import views

urlpatterns = [
    path("scans/", views.ScanListCreateView.as_view(), name="scan-list"),
    path("fields/<int:pk>/timeline/", views.FieldTimelineView.as_view(), name="field-timeline"),
    path("scans/<int:pk>/", views.ScanDetailView.as_view(), name="scan-detail"),
]
