"""Checks the farm and field forms (FM-01, FM-02). Every error has a code for translation."""

import datetime
from decimal import ROUND_HALF_UP, Decimal

from django.db.models import Sum
from django.utils import timezone
from rest_framework import serializers

from .models import AreaUnit, Crop, Disease, DiseaseAdvice, Farm, Field, KnowledgeSource, to_acres

MAX_ACRES = Decimal("100000")


class CropSerializer(serializers.ModelSerializer):
    class Meta:
        model = Crop
        fields = ["id", "code", "name_en", "name_ur"]


class DiseaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Disease
        fields = ["id", "crop", "code", "name_en", "name_ur"]


class KnowledgeSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = KnowledgeSource
        fields = ["id", "title", "publisher", "url"]


class DiseaseAdviceSerializer(serializers.ModelSerializer):
    source = KnowledgeSourceSerializer(read_only=True)

    class Meta:
        model = DiseaseAdvice
        fields = ["id", "text_en", "text_ur", "mentions_chemical", "source"]


class DiseaseDetailSerializer(serializers.ModelSerializer):
    """DD-09 and AA-01: a disease page - description, symptoms, treatment and prevention with sources."""

    crop = CropSerializer(read_only=True)
    symptoms_en = serializers.SerializerMethodField()
    symptoms_ur = serializers.SerializerMethodField()
    treatment = serializers.SerializerMethodField()
    prevention = serializers.SerializerMethodField()
    has_chemical_advice = serializers.SerializerMethodField()
    sources = serializers.SerializerMethodField()

    class Meta:
        model = Disease
        fields = [
            "id", "code", "name_en", "name_ur", "crop", "description_en", "description_ur",
            "symptoms_en", "symptoms_ur", "treatment", "prevention", "has_chemical_advice", "sources",
        ]

    @staticmethod
    def _lines(text):
        return [line.strip() for line in text.splitlines() if line.strip()]

    def get_symptoms_en(self, disease):
        return self._lines(disease.symptoms_en)

    def get_symptoms_ur(self, disease):
        return self._lines(disease.symptoms_ur)

    def _advice(self, disease, kind):
        return DiseaseAdviceSerializer([a for a in disease.advice.all() if a.kind == kind], many=True).data

    def get_treatment(self, disease):
        return self._advice(disease, "treatment")

    def get_prevention(self, disease):
        return self._advice(disease, "prevention")

    def get_has_chemical_advice(self, disease):
        return any(a.mentions_chemical for a in disease.advice.all())

    def get_sources(self, disease):
        seen = {}
        for advice in disease.advice.all():
            seen.setdefault(advice.source_id, advice.source)
        return KnowledgeSourceSerializer(seen.values(), many=True).data


class FieldSerializer(serializers.ModelSerializer):
    crop = serializers.PrimaryKeyRelatedField(queryset=Crop.objects.filter(is_active=True))
    crop_detail = CropSerializer(source="crop", read_only=True)
    farm_name = serializers.CharField(source="farm.name", read_only=True)

    class Meta:
        model = Field
        fields = [
            "id", "farm", "farm_name", "name", "crop", "crop_detail", "area_value", "area_unit", "area_acres",
            "planting_date", "village", "latitude", "longitude", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "farm", "area_acres", "created_at", "updated_at"]
        extra_kwargs = {
            # Rounded below instead of rejected when more decimals are sent.
            "latitude": {"max_digits": None, "decimal_places": None, "coerce_to_string": False},
            "longitude": {"max_digits": None, "decimal_places": None, "coerce_to_string": False},
        }

    def validate_name(self, value):
        if not value.strip():
            raise serializers.ValidationError("Please enter a field name.", code="field_name_required")
        return value.strip()

    def validate_area_value(self, value):
        if value <= 0:
            raise serializers.ValidationError("The area must be more than 0.", code="area_not_positive")
        return value

    def validate_planting_date(self, value):
        today = timezone.localdate()
        if value < datetime.date(1990, 1, 1) or value > today + datetime.timedelta(days=366):
            raise serializers.ValidationError(
                "Please enter a planting date between 1990 and one year from today.", code="planting_date_out_of_range"
            )
        return value

    def validate(self, attrs):
        # Area must be sensible once converted to acres.
        value = attrs.get("area_value", getattr(self.instance, "area_value", None))
        unit = attrs.get("area_unit", getattr(self.instance, "area_unit", AreaUnit.ACRE))
        if value is not None:
            if to_acres(value, unit) > MAX_ACRES:
                raise serializers.ValidationError({"area_value": [serializers.ErrorDetail(
                    "This area is too large. Please check the number and the unit.", code="area_too_large"
                )]})
            if to_acres(value, unit) <= 0:
                raise serializers.ValidationError({"area_value": [serializers.ErrorDetail(
                    "This area is too small. Please check the number and the unit.", code="area_not_positive"
                )]})

        # Location: both numbers or neither, inside valid ranges, rounded to about 1 km.
        lat = attrs.get("latitude", getattr(self.instance, "latitude", None))
        lon = attrs.get("longitude", getattr(self.instance, "longitude", None))
        if (lat is None) != (lon is None):
            raise serializers.ValidationError({"latitude": [serializers.ErrorDetail(
                "The location is incomplete.", code="location_incomplete"
            )]})
        if lat is not None:
            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                raise serializers.ValidationError({"latitude": [serializers.ErrorDetail(
                    "The location is not valid.", code="location_invalid"
                )]})
            attrs["latitude"] = Decimal(lat).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            attrs["longitude"] = Decimal(lon).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return attrs


class FarmSerializer(serializers.ModelSerializer):
    field_count = serializers.SerializerMethodField()
    total_acres = serializers.SerializerMethodField()

    class Meta:
        model = Farm
        fields = ["id", "name", "area_or_village", "field_count", "total_acres", "created_at", "updated_at"]
        read_only_fields = ["id", "field_count", "total_acres", "created_at", "updated_at"]

    def get_field_count(self, farm):
        return farm.fields.count()

    def get_total_acres(self, farm):
        total = farm.fields.aggregate(total=Sum("area_acres"))["total"] or Decimal("0")
        return str(total.quantize(Decimal("0.01")))

    def validate_name(self, value):
        name = value.strip()
        if not name:
            raise serializers.ValidationError("Please enter a farm name.", code="farm_name_required")
        owner = self.context["request"].user
        same = Farm.objects.filter(owner=owner, name__iexact=name)
        if self.instance:
            same = same.exclude(pk=self.instance.pk)
        if same.exists():
            raise serializers.ValidationError("You already have a farm with this name.", code="farm_name_taken")
        return name

    def validate_area_or_village(self, value):
        return value.strip()


class FarmDetailSerializer(FarmSerializer):
    # Named field_list because "fields" is a reserved name on serializers.
    field_list = FieldSerializer(source="fields", many=True, read_only=True)

    class Meta(FarmSerializer.Meta):
        fields = FarmSerializer.Meta.fields + ["field_list"]
