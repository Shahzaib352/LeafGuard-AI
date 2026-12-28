from django.urls import path

from aimodel import api as model_api
from audit import api as audit_api
from farms import admin_api as farms_admin

from . import admin_api

urlpatterns = [
    path("crops/", farms_admin.AdminCropListCreateView.as_view(), name="admin-crops"),
    path("crops/<int:pk>/", farms_admin.AdminCropDetailView.as_view(), name="admin-crop"),
    path("diseases/", farms_admin.AdminDiseaseListCreateView.as_view(), name="admin-diseases"),
    path("diseases/<int:pk>/", farms_admin.AdminDiseaseDetailView.as_view(), name="admin-disease"),
    path("models/", model_api.AdminModelListCreateView.as_view(), name="admin-models"),
    path("models/<int:pk>/", model_api.AdminModelDetailView.as_view(), name="admin-model"),
    path("ai-settings/", model_api.AdminAISettingsView.as_view(), name="admin-ai-settings"),
    path("audit/", audit_api.AuditLogListView.as_view(), name="admin-audit"),
    path("stats/", admin_api.AdminStatsView.as_view(), name="admin-stats"),
    path("users/", admin_api.AdminUserListView.as_view(), name="admin-users"),
    path("users/<int:pk>/suspend/", admin_api.AdminSuspendView.as_view(), name="admin-suspend"),
    path("users/<int:pk>/reactivate/", admin_api.AdminReactivateView.as_view(), name="admin-reactivate"),
    path("experts/", admin_api.AdminExpertCreateView.as_view(), name="admin-experts"),
    path("experts/<int:pk>/", admin_api.AdminExpertDetailView.as_view(), name="admin-expert"),
]
