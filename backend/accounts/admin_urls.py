from django.urls import path

from . import admin_api

urlpatterns = [
    path("stats/", admin_api.AdminStatsView.as_view(), name="admin-stats"),
    path("users/", admin_api.AdminUserListView.as_view(), name="admin-users"),
    path("users/<int:pk>/suspend/", admin_api.AdminSuspendView.as_view(), name="admin-suspend"),
    path("users/<int:pk>/reactivate/", admin_api.AdminReactivateView.as_view(), name="admin-reactivate"),
    path("experts/", admin_api.AdminExpertCreateView.as_view(), name="admin-experts"),
    path("experts/<int:pk>/", admin_api.AdminExpertDetailView.as_view(), name="admin-expert"),
]
