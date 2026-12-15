# Adds the supported crops (FM-02). More crops can be added later from the admin site.

from django.db import migrations

CROPS = [
    ("wheat", "Wheat", "گندم"),
    ("rice", "Rice", "چاول"),
    ("cotton", "Cotton", "کپاس"),
    ("sugarcane", "Sugarcane", "گنا"),
    ("maize", "Maize", "مکئی"),
    ("mango", "Mango", "آم"),
]


def add_crops(apps, schema_editor):
    Crop = apps.get_model("farms", "Crop")
    for order, (code, name_en, name_ur) in enumerate(CROPS, start=1):
        Crop.objects.update_or_create(
            code=code, defaults={"name_en": name_en, "name_ur": name_ur, "sort_order": order, "is_active": True}
        )


def remove_crops(apps, schema_editor):
    apps.get_model("farms", "Crop").objects.filter(code__in=[c[0] for c in CROPS]).delete()


class Migration(migrations.Migration):
    dependencies = [("farms", "0001_farms_and_fields")]
    operations = [migrations.RunPython(add_crops, remove_crops)]
