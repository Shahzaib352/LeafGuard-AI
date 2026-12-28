"""Checks for sending and updating scans (DD-01, DD-02, DD-03, FM-03)."""

from rest_framework import serializers

from farms.models import Crop, Field
from farms.serializers import CropSerializer, DiseaseSerializer

from .images import clean_leaf_image
from .models import Scan


class ScanFieldSerializer(serializers.ModelSerializer):
    farm_id = serializers.IntegerField(source="farm.id", read_only=True)
    farm_name = serializers.CharField(source="farm.name", read_only=True)

    class Meta:
        model = Field
        fields = ["id", "name", "farm_id", "farm_name"]


class OwnFieldField(serializers.PrimaryKeyRelatedField):
    """A field id that must belong to the signed-in user."""

    default_error_messages = {"does_not_exist": "Please choose one of your own fields."}

    def get_queryset(self):
        user = self.context["request"].user
        return Field.objects.filter(farm__owner=user).select_related("crop", "farm")


class ScanSerializer(serializers.ModelSerializer):
    image = serializers.ImageField(write_only=True)
    image_url = serializers.SerializerMethodField()
    crop = serializers.PrimaryKeyRelatedField(queryset=Crop.objects.filter(is_active=True), required=False, allow_null=True)
    field = OwnFieldField(required=False, allow_null=True)
    crop_detail = CropSerializer(source="crop", read_only=True)
    field_detail = ScanFieldSerializer(source="field", read_only=True)
    disease_detail = DiseaseSerializer(source="disease", read_only=True)
    predicted_crop_detail = CropSerializer(source="predicted_crop", read_only=True)
    review = serializers.SerializerMethodField()

    class Meta:
        model = Scan
        fields = [
            "id", "image", "image_url", "image_width", "image_height", "source", "crop", "crop_detail",
            "field", "field_detail", "status", "disease", "disease_detail", "confidence", "severity",
            "analysed_at", "is_healthy", "quality_issue", "crop_auto", "crop_mismatch", "predicted_crop_detail",
            "top_predictions", "model_version", "review", "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "image_width", "image_height", "status", "disease", "confidence", "severity",
            "analysed_at", "is_healthy", "quality_issue", "crop_auto", "crop_mismatch", "top_predictions",
            "model_version", "created_at", "updated_at",
        ]

    def get_review(self, scan):
        # ET-09 / ER-05: the expert review of this scan, if one was requested
        from reviews.serializers import ReviewSummarySerializer

        case = getattr(scan, "review", None)
        return ReviewSummarySerializer(case).data if case else None

    def get_image_url(self, scan):
        return scan.image.url if scan.image else None

    def validate_image(self, upload):
        cleaned, size = clean_leaf_image(upload)
        self._image_size = size
        return cleaned

    def validate(self, attrs):
        # FM-03: when a field is chosen and no crop is given, the field's crop is used.
        field = attrs.get("field")
        if field is not None and "crop" not in attrs and (self.instance is None or self.instance.crop_id is None):
            attrs["crop"] = field.crop if field.crop.is_active else None
        return attrs

    def create(self, validated_data):
        width, height = getattr(self, "_image_size", (0, 0))
        return super().create({**validated_data, "image_width": width, "image_height": height})


class ScanUpdateSerializer(ScanSerializer):
    """After sending, only the crop and the field can be changed (FM-03)."""

    class Meta(ScanSerializer.Meta):
        read_only_fields = ScanSerializer.Meta.read_only_fields + ["source"]
        extra_kwargs = {"image": {"required": False}}

    def get_fields(self):
        fields = super().get_fields()
        fields["image"].read_only = True
        fields["source"].read_only = True
        return fields
