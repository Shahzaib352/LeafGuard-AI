"""
The AI model versions of LeafGuard AI (ET-02).

Users only see the name and version of the current model, and the next one as
"Coming soon". Everything else (notes, dates, history) is for the admin.
"""

from decimal import Decimal

from django.db import models


class ModelRelease(models.Model):
    class Status(models.TextChoices):
        UPCOMING = "upcoming", "Coming soon"
        ACTIVE = "active", "In use"
        RETIRED = "retired", "Retired"

    name = models.CharField(max_length=40)
    version = models.CharField(max_length=20)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.UPCOMING)
    notes = models.TextField(blank=True, help_text="Admin only: training data, results, known problems.")
    released_at = models.DateTimeField(null=True, blank=True)
    retired_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        constraints = [models.UniqueConstraint(fields=["name", "version"], name="unique_model_name_version")]

    def __str__(self):
        return f"{self.name} {self.version} ({self.status})"

    @property
    def label(self):
        return f"{self.name} {self.version}"


class AISettings(models.Model):
    """AP-06: settings for the AI results. There is only ever one row."""

    confidence_threshold = models.DecimalField(
        max_digits=3, decimal_places=2, default=Decimal("0.70"),
        help_text="Results below this confidence are shown as 'not sure' (ET-05).",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "AI settings"
        verbose_name_plural = "AI settings"

    @classmethod
    def current(cls):
        settings, _ = cls.objects.get_or_create(pk=1)
        return settings
