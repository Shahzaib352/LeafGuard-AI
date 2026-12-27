"""
AP-05: the administrator manages the supported crops and diseases.

Crops and diseases are never deleted, because old fields and scans point to them.
Instead they can be hidden (and shown again) or retired (final).
Every change is written to the audit log.

GET, POST    /api/admin/crops/
PATCH        /api/admin/crops/<id>/
GET, POST    /api/admin/diseases/        (?crop=<id>)
PATCH        /api/admin/diseases/<id>/
"""

from django.db.models import Count, Max
from django.utils import timezone
from django.utils.text import slugify
from rest_framework import generics, serializers

from accounts.permissions import IsAdminRole
from audit.models import AuditLog, record

from .models import Crop, Disease

STATUSES = ("active", "hidden", "retired")


def clean_name(value, code):
    value = " ".join(value.split())
    if len(value) < 2:
        raise serializers.ValidationError("Please enter a name.", code=code)
    return value


def unique_code(model, name, **scope):
    base = slugify(name).replace("-", "_")[:30] or "item"
    code, number = base, 2
    while model.objects.filter(code=code, **scope).exists():
        code, number = f"{base}_{number}", number + 1
    return code


class CatalogItemSerializer(serializers.ModelSerializer):
    """Shared rules for crops and diseases."""

    status = serializers.ChoiceField(choices=STATUSES, required=False)

    def validate_status(self, value):
        if self.instance and self.instance.is_retired and value != "retired":
            raise serializers.ValidationError("A retired item cannot be used again.", code="retired_final")
        return value

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["status"] = instance.status
        return data

    def apply_status(self, instance, value):
        if value is None or value == instance.status:
            return
        instance.is_active = value == "active"
        if value == "retired":
            instance.is_retired = True
            instance.retired_at = timezone.now()

    def changes(self, instance, validated_data):
        """What will change, as {field: [old, new]}, for the audit log."""
        result = {}
        for field, new in validated_data.items():
            old = instance.status if field == "status" else getattr(instance, field)
            if old != new:
                result[field] = [str(old), str(new)]
        return result

    def update(self, instance, validated_data):
        status = validated_data.pop("status", None)
        self.apply_status(instance, status)
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()
        return instance


class AdminCropSerializer(CatalogItemSerializer):
    disease_count = serializers.IntegerField(read_only=True)
    field_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Crop
        fields = ["id", "code", "name_en", "name_ur", "sort_order", "status", "retired_at", "disease_count", "field_count"]
        read_only_fields = ["id", "code", "retired_at", "disease_count", "field_count"]

    def validate_name_en(self, value):
        value = clean_name(value, "crop_name_required")
        taken = Crop.objects.filter(name_en__iexact=value)
        if self.instance:
            taken = taken.exclude(pk=self.instance.pk)
        if taken.exists():
            raise serializers.ValidationError("A crop with this name already exists.", code="crop_name_taken")
        return value

    def validate_name_ur(self, value):
        return clean_name(value, "urdu_name_required")

    def create(self, validated_data):
        status = validated_data.pop("status", "active")
        if "sort_order" not in validated_data:  # new crops go to the end of the list
            validated_data["sort_order"] = (Crop.objects.aggregate(top=Max("sort_order"))["top"] or 0) + 1
        crop = Crop(code=unique_code(Crop, validated_data["name_en"]), **validated_data)
        self.apply_status(crop, status)
        crop.save()
        return crop


class AdminDiseaseSerializer(CatalogItemSerializer):
    crop = serializers.PrimaryKeyRelatedField(queryset=Crop.objects.all())
    crop_name = serializers.CharField(source="crop.name_en", read_only=True)

    class Meta:
        model = Disease
        fields = ["id", "crop", "crop_name", "code", "name_en", "name_ur", "sort_order", "status", "retired_at"]
        read_only_fields = ["id", "code", "crop_name", "retired_at"]

    def validate_crop(self, value):
        if self.instance and value != self.instance.crop:
            raise serializers.ValidationError("The crop of a disease cannot be changed.", code="crop_locked")
        if not self.instance and value.is_retired:
            raise serializers.ValidationError("Diseases cannot be added to a retired crop.", code="crop_retired")
        return value

    def validate_name_ur(self, value):
        return clean_name(value, "urdu_name_required")

    def validate(self, attrs):
        if "name_en" in attrs:
            name = clean_name(attrs["name_en"], "disease_name_required")
            crop = attrs.get("crop") or self.instance.crop
            taken = Disease.objects.filter(crop=crop, name_en__iexact=name)
            if self.instance:
                taken = taken.exclude(pk=self.instance.pk)
            if taken.exists():
                raise serializers.ValidationError(
                    {"name_en": [serializers.ErrorDetail("This crop already has a disease with this name.", code="disease_name_taken")]}
                )
            attrs["name_en"] = name
        return attrs

    def create(self, validated_data):
        status = validated_data.pop("status", "active")
        if "sort_order" not in validated_data:
            top = Disease.objects.filter(crop=validated_data["crop"]).aggregate(top=Max("sort_order"))["top"]
            validated_data["sort_order"] = (top or 0) + 1
        disease = Disease(code=unique_code(Disease, validated_data["name_en"], crop=validated_data["crop"]), **validated_data)
        self.apply_status(disease, status)
        disease.save()
        return disease


class AdminCropListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdminRole]
    serializer_class = AdminCropSerializer
    pagination_class = None

    def get_queryset(self):
        return Crop.objects.annotate(
            disease_count=Count("diseases", distinct=True), field_count=Count("fields", distinct=True)
        )

    def perform_create(self, serializer):
        crop = serializer.save()
        record(self.request.user, AuditLog.Action.CROP_ADDED, details={"crop": crop.name_en, "status": crop.status})


class AdminCropDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAdminRole]
    serializer_class = AdminCropSerializer
    http_method_names = ["get", "patch"]

    def get_queryset(self):
        return AdminCropListCreateView.get_queryset(self)

    def perform_update(self, serializer):
        changes = serializer.changes(serializer.instance, serializer.validated_data)
        crop = serializer.save()
        if changes:
            record(self.request.user, AuditLog.Action.CROP_CHANGED, details={"crop": crop.name_en, "changes": changes})


class AdminDiseaseListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdminRole]
    serializer_class = AdminDiseaseSerializer
    pagination_class = None

    def get_queryset(self):
        diseases = Disease.objects.select_related("crop")
        crop = self.request.query_params.get("crop")
        if crop and crop.isdigit():
            diseases = diseases.filter(crop_id=crop)
        return diseases

    def perform_create(self, serializer):
        disease = serializer.save()
        record(
            self.request.user, AuditLog.Action.DISEASE_ADDED,
            details={"crop": disease.crop.name_en, "disease": disease.name_en, "status": disease.status},
        )


class AdminDiseaseDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAdminRole]
    serializer_class = AdminDiseaseSerializer
    http_method_names = ["get", "patch"]
    queryset = Disease.objects.select_related("crop")

    def perform_update(self, serializer):
        changes = serializer.changes(serializer.instance, serializer.validated_data)
        disease = serializer.save()
        if changes:
            record(
                self.request.user, AuditLog.Action.DISEASE_CHANGED,
                details={"crop": disease.crop.name_en, "disease": disease.name_en, "changes": changes},
            )
