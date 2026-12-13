from django.contrib import admin

from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """Read-only view of the audit log in the Django admin site."""

    list_display = ["created_at", "actor_email", "action", "target_email", "reason"]
    list_filter = ["action"]
    search_fields = ["actor_email", "target_email", "reason"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
