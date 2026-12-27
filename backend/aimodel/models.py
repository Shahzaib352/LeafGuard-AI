"""
The AI model versions of LeafGuard AI (ET-02).

Users only see the name and version of the current model, and the next one as
"Coming soon". Everything else (notes, dates, history) is for the admin.
"""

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
