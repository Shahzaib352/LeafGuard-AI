"""
Crops, farms and fields (FM-01, FM-02).

- Crop:  the supported crops. Stored in the database so the list can be
         changed from the admin site without changing code.
- Farm:  belongs to one user; has a name and an optional area or village.
- Field: a plot on a farm with its crop, area and planting date, and an
         optional approximate location.
"""

from decimal import ROUND_HALF_UP, Decimal

from django.conf import settings
from django.db import models


class Crop(models.Model):
    code = models.SlugField(max_length=30, unique=True)
    name_en = models.CharField("name (English)", max_length=60)
    name_ur = models.CharField("name (Urdu)", max_length=60)
    is_active = models.BooleanField(default=True, help_text="Only active crops can be chosen.")
    # AP-05: a retired crop is kept for old records but can never be chosen again.
    is_retired = models.BooleanField(default=False)
    retired_at = models.DateTimeField(null=True, blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name_en"]

    def __str__(self):
        return self.name_en

    @property
    def status(self):
        return catalog_status(self)


def catalog_status(item):
    """AP-05: "active" (shown to users), "hidden" (not shown, can be shown again) or "retired" (final)."""
    if item.is_retired:
        return "retired"
    return "active" if item.is_active else "hidden"


class Disease(models.Model):
    """AP-05: a disease the app supports, for one crop. Managed by the admin."""

    crop = models.ForeignKey(Crop, on_delete=models.PROTECT, related_name="diseases")
    code = models.SlugField(max_length=40)
    name_en = models.CharField("name (English)", max_length=80)
    name_ur = models.CharField("name (Urdu)", max_length=80)
    is_active = models.BooleanField(default=True)
    is_retired = models.BooleanField(default=False)
    retired_at = models.DateTimeField(null=True, blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    # DD-09: short description and symptoms from the knowledge base (one symptom per line).
    description_en = models.TextField(blank=True)
    description_ur = models.TextField(blank=True)
    symptoms_en = models.TextField(blank=True, help_text="One symptom per line.")
    symptoms_ur = models.TextField(blank=True, help_text="One symptom per line.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["crop__sort_order", "sort_order", "name_en"]
        constraints = [models.UniqueConstraint(fields=["crop", "code"], name="unique_disease_code_per_crop")]

    def __str__(self):
        return f"{self.crop.name_en}: {self.name_en}"

    @property
    def status(self):
        return catalog_status(self)


class Farm(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="farms")
    name = models.CharField(max_length=100)
    area_or_village = models.CharField(max_length=150, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class AreaUnit(models.TextChoices):
    ACRE = "acre", "Acre"
    KANAL = "kanal", "Kanal"
    MARLA = "marla", "Marla"
    SQUARE_FEET = "sq_ft", "Square feet"


# How many acres one unit is. Punjab revenue standard:
# 1 acre = 8 kanal = 160 marla = 43,560 square feet (1 marla = 272.25 sq ft).
ACRES_PER_UNIT = {
    AreaUnit.ACRE: Decimal("1"),
    AreaUnit.KANAL: Decimal("1") / Decimal("8"),
    AreaUnit.MARLA: Decimal("1") / Decimal("160"),
    AreaUnit.SQUARE_FEET: Decimal("1") / Decimal("43560"),
}


def to_acres(value, unit):
    return (Decimal(value) * ACRES_PER_UNIT[unit]).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


class Field(models.Model):
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name="fields")
    name = models.CharField(max_length=100)
    crop = models.ForeignKey(Crop, on_delete=models.PROTECT, related_name="fields")
    # The area as the farmer entered it, and the same area in acres for totals.
    area_value = models.DecimalField(max_digits=12, decimal_places=2)
    area_unit = models.CharField(max_length=10, choices=AreaUnit.choices, default=AreaUnit.ACRE)
    area_acres = models.DecimalField(max_digits=12, decimal_places=4, editable=False)
    planting_date = models.DateField()
    # Optional, approximate location only: rounded to 2 decimal places (about 1 km).
    village = models.CharField(max_length=150, blank=True)
    latitude = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    longitude = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        self.area_acres = to_acres(self.area_value, self.area_unit)
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.farm} / {self.name}"


class KnowledgeSource(models.Model):
    """AA-01: where a piece of advice comes from."""

    title = models.CharField(max_length=200)
    publisher = models.CharField(max_length=200)
    url = models.URLField(max_length=500)

    def __str__(self):
        return f"{self.publisher}: {self.title}"


class DiseaseAdvice(models.Model):
    """AA-01: one treatment or prevention step for a disease, with its source.

    AA-10: steps that mention a chemical are marked, so the safety notice is shown.
    """

    class Kind(models.TextChoices):
        TREATMENT = "treatment", "Treatment"
        PREVENTION = "prevention", "Prevention"

    disease = models.ForeignKey(Disease, on_delete=models.CASCADE, related_name="advice")
    kind = models.CharField(max_length=12, choices=Kind.choices)
    text_en = models.TextField()
    text_ur = models.TextField()
    mentions_chemical = models.BooleanField(default=False)
    source = models.ForeignKey(KnowledgeSource, on_delete=models.PROTECT, related_name="advice")
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["kind", "sort_order", "id"]

    def __str__(self):
        return f"{self.disease}: {self.kind} {self.sort_order}"
