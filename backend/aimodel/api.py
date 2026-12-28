"""
ET-02: model name and version.

GET          /api/model/                  every signed-in user: current and upcoming name and version only
GET, POST    /api/admin/models/           admin: all versions with notes, plus training-data numbers
PATCH        /api/admin/models/<id>/      admin: edit, or release ("active") / retire
"""

from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from rest_framework import generics, serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdminRole
from audit.models import AuditLog, record
from scans.models import Scan

import json
from decimal import Decimal
from pathlib import Path

from django.conf import settings

from .analysis import analyse_waiting
from .inference import files_ready, get_model, model_folder
from .models import AISettings, ModelRelease

User = get_user_model()


def public(release):
    return {"name": release.name, "version": release.version} if release else None


class ModelInfoView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        current = ModelRelease.objects.filter(status="active").order_by("-released_at").first()
        upcoming = ModelRelease.objects.filter(status="upcoming").order_by("created_at").first()
        return Response({"current": public(current), "upcoming": public(upcoming)})


class AdminModelSerializer(serializers.ModelSerializer):
    files_ready = serializers.SerializerMethodField()

    class Meta:
        model = ModelRelease
        fields = ["id", "name", "version", "status", "notes", "files_ready", "released_at", "retired_at", "created_at"]
        read_only_fields = ["id", "files_ready", "released_at", "retired_at", "created_at"]

    def get_files_ready(self, release):
        return files_ready(release)

    def validate_name(self, value):
        value = " ".join(value.split())
        if not value:
            raise serializers.ValidationError("Please enter a name.", code="model_name_required")
        return value

    def validate_version(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Please enter a version.", code="model_version_required")
        return value

    def validate_status(self, value):
        old = self.instance.status if self.instance else None
        # A retired version can be made active again (switch back to an older model).
        allowed = {None: {"upcoming"}, "upcoming": {"upcoming", "active"}, "active": {"active", "retired"}, "retired": {"retired", "active"}}
        if value not in allowed[old]:
            raise serializers.ValidationError("This status change is not allowed.", code="model_status_not_allowed")
        if value == "active" and old != "active" and not files_ready(self.instance):
            raise serializers.ValidationError(
                "The model files of this version are not on the server.", code="model_files_missing"
            )
        return value

    def validate(self, attrs):
        name = attrs.get("name", self.instance.name if self.instance else None)
        version = attrs.get("version", self.instance.version if self.instance else None)
        taken = ModelRelease.objects.filter(name__iexact=name, version__iexact=version)
        if self.instance:
            taken = taken.exclude(pk=self.instance.pk)
            if self.instance.status != "upcoming" and ("name" in attrs or "version" in attrs) and (
                name != self.instance.name or version != self.instance.version
            ):
                raise serializers.ValidationError(
                    {"version": [serializers.ErrorDetail("A released model cannot be renamed.", code="model_locked")]}
                )
        if taken.exists():
            raise serializers.ValidationError(
                {"version": [serializers.ErrorDetail("This name and version already exist.", code="model_version_taken")]}
            )
        return attrs


class AdminModelListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdminRole]
    serializer_class = AdminModelSerializer
    queryset = ModelRelease.objects.all()
    pagination_class = None

    def list(self, request, *args, **kwargs):
        return Response({
            "releases": self.get_serializer(self.get_queryset(), many=True).data,
            "training": {
                "consenting_users": User.objects.filter(role="user", training_consent=True, is_active=True).count(),
                "eligible_scans": Scan.objects.for_training().count(),
                "all_scans": Scan.objects.count(),
            },
        })

    def perform_create(self, serializer):
        release = serializer.save(status="upcoming")
        record(self.request.user, AuditLog.Action.MODEL_ADDED, details={"model": release.label})


class AdminModelDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAdminRole]
    serializer_class = AdminModelSerializer
    queryset = ModelRelease.objects.all()
    http_method_names = ["get", "patch"]

    @transaction.atomic
    def perform_update(self, serializer):
        release = serializer.instance
        old = {"name": release.name, "version": release.version, "status": release.status, "notes": release.notes}
        new_status = serializer.validated_data.get("status", release.status)
        now = timezone.now()
        extra = {}
        if old["status"] in ("upcoming", "retired") and new_status == "active":
            # Releasing a model retires the one in use, so there is only ever one current model.
            ModelRelease.objects.filter(status="active").update(status="retired", retired_at=now)
            extra["released_at"] = now
            extra["retired_at"] = None
        if old["status"] == "active" and new_status == "retired":
            extra["retired_at"] = now
        release = serializer.save(**extra)
        changes = {k: [str(v), str(getattr(release, k))] for k, v in old.items() if v != getattr(release, k) and k != "notes"}
        if old["notes"] != release.notes:
            changes["notes"] = ["…", "…"]
        if not changes:
            return
        action = AuditLog.Action.MODEL_RELEASED if extra.get("released_at") else AuditLog.Action.MODEL_CHANGED
        record(self.request.user, action, details={"model": release.label, "changes": changes})
        if extra.get("released_at"):
            # Scans uploaded while no model was released are analysed now.
            transaction.on_commit(analyse_waiting)



class AISettingsSerializer(serializers.Serializer):
    confidence_threshold = serializers.DecimalField(
        max_digits=3, decimal_places=2, min_value=Decimal("0.30"), max_value=Decimal("0.95")
    )


class AdminAISettingsView(APIView):
    """AP-06: GET/PATCH /api/admin/ai-settings/ - the confidence threshold, with the
    test-set table that shows how many results are kept and how accurate they are."""

    permission_classes = [IsAdminRole]

    def _reply(self):
        current = AISettings.current()
        model = get_model()
        # Test results of the model in use; before any release, of the next one.
        active = (ModelRelease.objects.filter(status="active").order_by("-released_at").first()
                  or ModelRelease.objects.filter(status="upcoming").order_by("created_at").first())
        metrics_file = model_folder(active) / "metrics.json" if active else None
        metrics = json.loads(metrics_file.read_text()) if metrics_file and metrics_file.exists() else {}
        return Response({
            "confidence_threshold": str(current.confidence_threshold),
            "model_available": model is not None,
            "model_files": model.label if model else None,
            "test_accuracy": metrics.get("test_accuracy"),
            "test_macro_f1": metrics.get("test_macro_f1"),
            "threshold_table": metrics.get("threshold_table", []),
        })

    def get(self, request):
        return self._reply()

    def patch(self, request):
        serializer = AISettingsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        current = AISettings.current()
        new = serializer.validated_data["confidence_threshold"]
        if new != current.confidence_threshold:
            record(request.user, AuditLog.Action.AI_SETTINGS_CHANGED, details={
                "changes": {"confidence_threshold": [str(current.confidence_threshold), str(new)]}
            })
            current.confidence_threshold = new
            current.save()
        return self._reply()
