from django.urls import path

from . import views

urlpatterns = [
    path("scans/<int:pk>/review/", views.RequestReviewView.as_view(), name="request-review"),
    path("expert/cases/", views.ExpertCaseListView.as_view(), name="expert-cases"),
    path("expert/cases/<int:pk>/", views.ExpertCaseDetailView.as_view(), name="expert-case"),
    path("expert/cases/<int:pk>/decision/", views.ExpertDecisionView.as_view(), name="expert-decision"),
    path("notifications/", views.NotificationListView.as_view(), name="notifications"),
    path("notifications/read/", views.NotificationReadView.as_view(), name="notifications-read"),
]
