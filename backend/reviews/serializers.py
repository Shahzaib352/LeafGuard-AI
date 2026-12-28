from rest_framework import serializers

from farms.models import Disease
from farms.serializers import CropSerializer, DiseaseSerializer
from scans.models import Scan

from .models import Notification, ReviewCase


class ReviewSummarySerializer(serializers.ModelSerializer):
    """The review as the user sees it on their scan (ET-09, ER-05)."""

    disease_detail = DiseaseSerializer(source="disease", read_only=True)
    expert_name = serializers.SerializerMethodField()

    class Meta:
        model = ReviewCase
        fields = [
            "status", "farmer_note", "decision", "disease_detail", "is_healthy", "reason",
            "expert_name", "reviewed_at", "created_at",
        ]

    def get_expert_name(self, case):
        return case.expert.full_name if case.expert else ""


class ReviewRequestSerializer(serializers.Serializer):
    note = serializers.CharField(max_length=500, required=False, allow_blank=True, trim_whitespace=True)


class CaseScanSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    crop_detail = CropSerializer(source="crop", read_only=True)
    predicted_crop_detail = CropSerializer(source="predicted_crop", read_only=True)
    disease_detail = DiseaseSerializer(source="disease", read_only=True)
    field_name = serializers.SerializerMethodField()

    class Meta:
        model = Scan
        fields = [
            "id", "image_url", "source", "status", "crop", "crop_detail", "crop_auto", "crop_mismatch",
            "predicted_crop_detail", "disease_detail", "is_healthy", "confidence", "top_predictions",
            "model_version", "field_name", "created_at",
        ]

    def get_image_url(self, scan):
        return scan.image.url if scan.image else None

    def get_field_name(self, scan):
        return scan.field.name if scan.field else ""


class ExpertCaseSerializer(serializers.ModelSerializer):
    """A case as the expert sees it (ER-01 list, ER-02 detail). The user's email is not shown."""

    scan = CaseScanSerializer(read_only=True)
    farmer_name = serializers.SerializerMethodField()
    disease_detail = DiseaseSerializer(source="disease", read_only=True)
    expert_name = serializers.SerializerMethodField()
    low_confidence = serializers.SerializerMethodField()

    class Meta:
        model = ReviewCase
        fields = [
            "id", "status", "farmer_note", "farmer_name", "scan", "low_confidence", "decision",
            "disease_detail", "is_healthy", "reason", "expert_name", "reviewed_at", "created_at",
        ]

    def get_farmer_name(self, case):
        return case.scan.owner.full_name

    def get_expert_name(self, case):
        return case.expert.full_name if case.expert else ""

    def get_low_confidence(self, case):
        return case.scan.status == "uncertain"


class DecisionSerializer(serializers.Serializer):
    """ER-03: confirm the AI result, or choose another disease of the crop (or Healthy)."""

    decision = serializers.ChoiceField(choices=ReviewCase.Decision.choices)
    disease = serializers.PrimaryKeyRelatedField(
        queryset=Disease.objects.filter(is_active=True), required=False, allow_null=True
    )
    is_healthy = serializers.BooleanField(required=False, default=False)
    reason = serializers.CharField(max_length=500, trim_whitespace=True)

    def validate(self, attrs):
        case = self.context["case"]
        scan = case.scan
        if attrs["decision"] == "confirmed":
            if scan.status != "analysed":
                raise serializers.ValidationError(
                    {"decision": "This scan has no confident AI result to confirm. Choose the correct result."},
                    code="nothing_to_confirm",
                )
            attrs["disease"], attrs["is_healthy"] = scan.disease, scan.is_healthy
            return attrs
        disease, healthy = attrs.get("disease"), attrs.get("is_healthy")
        if bool(disease) == bool(healthy):
            raise serializers.ValidationError(
                {"disease": "Choose one disease, or Healthy."}, code="choose_one"
            )
        crops = {c.id for c in (scan.crop, scan.predicted_crop) if c}
        if disease and crops and disease.crop_id not in crops:
            raise serializers.ValidationError(
                {"disease": "Choose a disease of this scan's crop."}, code="wrong_crop"
            )
        return attrs


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "kind", "scan", "is_read", "created_at"]
