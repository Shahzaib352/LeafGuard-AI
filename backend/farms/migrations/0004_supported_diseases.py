"""AP-05: the diseases of the Disease Library list (agreed for FYP-1).

Cotton and sugarcane have no diseases yet; the admin can add them later.
"""

from django.db import migrations

DISEASES = {
    "wheat": [
        ("yellow_rust", "Yellow rust (stripe rust)", "پیلی کنگی"),
        ("brown_rust", "Brown rust (leaf rust)", "بھوری کنگی"),
        ("septoria_leaf_blotch", "Septoria leaf blotch", "سیپٹوریا پتوں کا دھبہ"),
        ("powdery_mildew", "Powdery mildew", "سفوفی پھپھوندی"),
    ],
    "rice": [
        ("bacterial_leaf_blight", "Bacterial leaf blight", "بیکٹیریائی پتوں کا جھلساؤ"),
        ("brown_spot", "Brown spot", "بھورے دھبے"),
        ("leaf_blast", "Leaf blast", "پتوں کا بلاسٹ"),
    ],
    "maize": [
        ("common_rust", "Common rust", "عام کنگی"),
        ("leaf_blight", "Leaf blight (northern/southern)", "پتوں کا جھلساؤ"),
        ("gray_leaf_spot", "Gray leaf spot", "پتوں کے سرمئی دھبے"),
    ],
    "mango": [
        ("anthracnose", "Anthracnose", "اینتھراکنوز"),
        ("powdery_mildew", "Powdery mildew", "سفوفی پھپھوندی"),
        ("sooty_mould", "Sooty mould", "کالی پھپھوندی"),
        ("die_back", "Die back", "ڈائی بیک (شاخوں کا سوکھنا)"),
        ("bacterial_canker", "Bacterial canker", "بیکٹیریائی کینکر"),
    ],
}


def add_diseases(apps, schema_editor):
    Crop = apps.get_model("farms", "Crop")
    Disease = apps.get_model("farms", "Disease")
    for crop_code, diseases in DISEASES.items():
        crop = Crop.objects.filter(code=crop_code).first()
        if not crop:
            continue
        for order, (code, name_en, name_ur) in enumerate(diseases, start=1):
            Disease.objects.get_or_create(
                crop=crop, code=code, defaults={"name_en": name_en, "name_ur": name_ur, "sort_order": order}
            )


def remove_diseases(apps, schema_editor):
    apps.get_model("farms", "Disease").objects.all().delete()


class Migration(migrations.Migration):
    dependencies = [("farms", "0003_diseases")]
    operations = [migrations.RunPython(add_diseases, remove_diseases)]
