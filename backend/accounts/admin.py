from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Shows LeafGuard AI users in the Django admin site."""

    ordering = ["-date_joined"]
    list_display = ["email", "full_name", "role", "is_email_verified", "is_active", "date_joined"]
    list_filter = ["role", "is_active", "is_email_verified", "preferred_language"]
    search_fields = ["email", "full_name", "phone"]
    readonly_fields = ["date_joined", "last_login"]

    fieldsets = [
        (None, {"fields": ["email", "password"]}),
        ("Profile", {"fields": ["full_name", "phone", "preferred_language"]}),
        ("Account", {"fields": ["role", "is_email_verified", "privacy_accepted_at", "privacy_notice_version", "is_active"]}),
        ("Admin site access", {"fields": ["is_staff", "is_superuser", "groups", "user_permissions"]}),
        ("Dates", {"fields": ["date_joined", "last_login"]}),
    ]
    add_fieldsets = [
        (None, {
            "classes": ["wide"],
            "fields": ["email", "full_name", "role", "password1", "password2"],
        }),
    ]
