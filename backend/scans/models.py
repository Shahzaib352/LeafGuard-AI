"""
Leaf scans (DD-01, DD-02, DD-03, FM-03).

A scan is one leaf photo sent by a user, uploaded or taken with the camera.
The crop is optional, and the scan can be linked to one of the user's fields
when it is sent or later. The AI model comes in Sprint 3, so every scan waits
with the status "pending" until then.
"""

import uuid

from django.conf import settings
from django.db import models


def scan_image_path(scan, filename):
    # A random file name, so photo addresses cannot be guessed.
    return f"scans/{uuid.uuid4().hex}.jpg"


class ScanQuerySet(models.QuerySet):
    def for_training(self):
        """ET-10: only photos of users who agreed may ever be used to train the model."""
        return self.filter(owner__training_consent=True, owner__is_active=True)


class Scan(models.Model):
    objects = ScanQuerySet.as_manager()

    class Source(models.TextChoices):
        UPLOAD = "upload", "Uploaded photo"
        CAMERA = "camera", "Camera photo"

    class Status(models.TextChoices):
        PENDING = "pending", "Waiting for analysis"
        ANALYSED = "analysed", "Analysed"

    class Severity(models.TextChoices):
        # FM-05: how badly the leaf is affected. Filled in by the model from Sprint 3.
        HEALTHY = "healthy", "Healthy"
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="scans")
    image = models.ImageField(upload_to=scan_image_path)
    image_width = models.PositiveIntegerField(default=0)
    image_height = models.PositiveIntegerField(default=0)
    source = models.CharField(max_length=10, choices=Source.choices, default=Source.UPLOAD)
    # Both optional. If a crop or field is removed later, the scan stays.
    crop = models.ForeignKey("farms.Crop", on_delete=models.SET_NULL, null=True, blank=True, related_name="scans")
    field = models.ForeignKey("farms.Field", on_delete=models.SET_NULL, null=True, blank=True, related_name="scans")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    # The AI result. Empty until the model is added in Sprint 3.
    disease = models.ForeignKey("farms.Disease", on_delete=models.SET_NULL, null=True, blank=True, related_name="scans")
    confidence = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True)
    severity = models.CharField(max_length=10, choices=Severity.choices, blank=True)
    analysed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Scan {self.pk} by {self.owner}"
