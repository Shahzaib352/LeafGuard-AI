from django.contrib import admin

from .models import Crop, Disease, DiseaseAdvice, Farm, Field, KnowledgeSource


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



class DiseaseAdviceInline(admin.StackedInline):
    model = DiseaseAdvice
    extra = 0
    fields = ["kind", "text_en", "text_ur", "mentions_chemical", "source", "sort_order"]


@admin.register(Disease)
class DiseaseAdmin(admin.ModelAdmin):
    """Knowledge base: edit descriptions, symptoms, treatment and prevention."""

    list_display = ["name_en", "crop", "is_active", "is_retired"]
    list_filter = ["crop"]
    inlines = [DiseaseAdviceInline]


@admin.register(KnowledgeSource)
class KnowledgeSourceAdmin(admin.ModelAdmin):
    list_display = ["title", "publisher", "url"]
