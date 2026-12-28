from django.db import migrations

NOTES = (
    "Pulse 1.0 = MobileNetV3-Large, trained on Kaggle on the same data and split as Vision 1.0. "
    "Test set (2,650 photos): accuracy 98.0%, macro-F1 0.977, weakest class rice leaf blast 0.940. "
    "About 4 ms per photo on CPU, model file 16.9 MB. Chosen over Vision 1.0 (97.0%, 0.966) and "
    "Apex 1.0 / ResNet-50 (98.0%, 0.977, but 31 ms per photo and 94 MB). Details: LeafGuard AI - Model Log."
)


def add_pulse(apps, schema_editor):
    ModelRelease = apps.get_model("aimodel", "ModelRelease")
    ModelRelease.objects.get_or_create(name="Pulse", version="1.0", defaults={"status": "upcoming", "notes": NOTES})


def remove_pulse(apps, schema_editor):
    apps.get_model("aimodel", "ModelRelease").objects.filter(name="Pulse", version="1.0", status="upcoming").delete()


class Migration(migrations.Migration):
    dependencies = [("aimodel", "0003_ai_settings")]
    operations = [migrations.RunPython(add_pulse, remove_pulse)]
