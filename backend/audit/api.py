"""
AP-09: the administrator reads the audit log.

GET /api/admin/audit/?q=<text>&action=<action>&page=<n>

The log is read-only: there is no way to add, change or delete entries through the API.
"""

from django.db.models import Q, TextField
from django.db.models.functions import Cast
from rest_framework import generics, serializers
from rest_framework.pagination import PageNumberPagination

from accounts.permissions import IsAdminRole

from .models import AuditLog


class AuditPages(PageNumberPagination):
    page_size = 25


class AuditLogSerializer(serializers.ModelSerializer):
    actor = serializers.SerializerMethodField()

    class Meta:
        model = AuditLog
        fields = ["id", "created_at", "actor", "action", "target_email", "reason", "details"]
        read_only_fields = fields

    def get_actor(self, entry):
        """Who did it. A deleted account shows only its number."""
        if entry.actor_email:
            return {"email": entry.actor_email, "name": entry.actor.full_name if entry.actor else ""}
        return {"email": "", "name": "", "deleted_user_id": entry.details.get("user_id")}


class AuditLogListView(generics.ListAPIView):
    permission_classes = [IsAdminRole]
    serializer_class = AuditLogSerializer
    pagination_class = AuditPages

    def get_queryset(self):
        entries = AuditLog.objects.select_related("actor")
        action = self.request.query_params.get("action", "")
        if action in AuditLog.Action.values:
            entries = entries.filter(action=action)
        query = self.request.query_params.get("q", "").strip()[:100]
        if query:
            entries = entries.annotate(details_text=Cast("details", TextField())).filter(
                Q(actor_email__icontains=query)
                | Q(actor__full_name__icontains=query)
                | Q(target_email__icontains=query)
                | Q(reason__icontains=query)
                | Q(details_text__icontains=query)
            )
        return entries
