"""
Audit log (AP-02 records entries; AP-09 will add a page to read them).

Each entry says who did what to which account, when, and why. The target's
email is copied into the entry so the record stays readable even if that
account is deleted later.
"""

from django.conf import settings
from django.db import models


class AuditLog(models.Model):
    class Action(models.TextChoices):
        LOGIN = "login", "Signed in"
        USER_SUSPENDED = "user_suspended", "Account suspended"
        USER_REACTIVATED = "user_reactivated", "Account reactivated"
        EXPERT_CREATED = "expert_created", "Expert account created"
        EXPERT_UPDATED = "expert_updated", "Expert details changed"
        EXPERT_DELETED = "expert_deleted", "Expert account deleted"
        ACCOUNT_DELETED = "account_deleted", "User deleted their own account"
        CROP_ADDED = "crop_added", "Crop added"
        CROP_CHANGED = "crop_changed", "Crop changed"
        DISEASE_ADDED = "disease_added", "Disease added"
        DISEASE_CHANGED = "disease_changed", "Disease changed"
        MODEL_ADDED = "model_added", "AI model version added"
        MODEL_CHANGED = "model_changed", "AI model version changed"
        MODEL_RELEASED = "model_released", "AI model version released"
        AI_SETTINGS_CHANGED = "ai_settings_changed", "AI settings changed"
        REVIEW_DONE = "review_done", "Expert reviewed a scan"

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="audit_actions"
    )
    actor_email = models.EmailField()
    action = models.CharField(max_length=40, choices=Action.choices)
    target = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="audit_entries"
    )
    target_email = models.EmailField(blank=True)
    reason = models.CharField(max_length=500, blank=True)
    details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.created_at:%Y-%m-%d %H:%M} {self.actor_email} {self.action} {self.target_email}"


def record(actor, action, target=None, reason="", details=None):
    """Saves one audit log entry."""
    return AuditLog.objects.create(
        actor=actor,
        actor_email=actor.email,
        action=action,
        target=target,
        target_email=target.email if target else "",
        reason=reason or "",
        details=details or {},
    )
