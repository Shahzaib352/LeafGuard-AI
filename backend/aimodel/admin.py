from django.contrib import admin

from .models import AISettings, ModelRelease


@admin.register(ModelRelease)
class ModelReleaseAdmin(admin.ModelAdmin):
    list_display = ["name", "version", "status", "released_at", "retired_at"]


admin.site.register(AISettings)
