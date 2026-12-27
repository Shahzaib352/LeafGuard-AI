from django.contrib import admin

from .models import Crop, Farm, Field


@admin.register(Crop)
class CropAdmin(admin.ModelAdmin):
    """The admin can add crops or switch them off here (FYP-2 can add more crops)."""

    list_display = ["name_en", "name_ur", "code", "is_active", "is_retired", "sort_order"]
    list_editable = ["is_active", "sort_order"]


class FieldInline(admin.TabularInline):
    model = Field
    extra = 0
    readonly_fields = ["area_acres"]


@admin.register(Farm)
class FarmAdmin(admin.ModelAdmin):
    list_display = ["name", "owner", "area_or_village", "created_at"]
    search_fields = ["name", "owner__email", "area_or_village"]
    inlines = [FieldInline]
