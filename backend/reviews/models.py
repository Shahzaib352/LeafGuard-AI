"""
Expert review of a scan (Sprint 3).

ET-09  the user asks an expert to look at a result (with an optional note)
ER-01  experts see the cases waiting for review
ER-02  an expert opens a case
ER-03  the expert confirms or corrects the AI result and gives a reason
ER-05  the user is told (in the app and by email) and sees both results side by side
"""

from django.conf import settings
from django.db import models


class ReviewCase(models.Model):
    class Status(models.TextChoices):
        WAITING = "waiting", "Waiting for an expert"
        REVIEWED = "reviewed", "Reviewed"

    class Decision(models.TextChoices):
        CONFIRMED = "confirmed", "AI result confirmed"
        CORRECTED = "corrected", "AI result corrected"

    scan = models.OneToOneField("scans.Scan", on_delete=models.CASCADE, related_name="review")
    farmer_note = models.CharField(max_length=500, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.WAITING)
    # Filled in by the expert (ER-03)
    expert = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="reviews_done"
    )
    decision = models.CharField(max_length=10, choices=Decision.choices, blank=True)
    disease = models.ForeignKey("farms.Disease", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    is_healthy = models.BooleanField(default=False)
    reason = models.CharField(max_length=500, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Review of scan {self.scan_id} ({self.status})"


class Notification(models.Model):
    """A message in the user's bell menu (ER-05)."""

    class Kind(models.TextChoices):
        REVIEW_DONE = "review_done", "An expert reviewed your scan"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    kind = models.CharField(max_length=20, choices=Kind.choices)
    scan = models.ForeignKey("scans.Scan", null=True, blank=True, on_delete=models.CASCADE, related_name="+")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
