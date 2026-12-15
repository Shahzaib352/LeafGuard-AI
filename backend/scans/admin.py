from django.contrib import admin

from .models import Scan


@admin.register(Scan)
class ScanAdmin(admin.ModelAdmin):
    list_display = ("id", "owner", "crop", "field", "source", "status", "created_at")
    list_filter = ("status", "source", "crop")
    search_fields = ("owner__email",)
    readonly_fields = ("image", "image_width", "image_height", "created_at", "updated_at")
