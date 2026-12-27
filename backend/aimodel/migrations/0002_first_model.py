from django.db import migrations


def add_first_model(apps, schema_editor):
    apps.get_model("aimodel", "ModelRelease").objects.get_or_create(
        name="Vision", version="1.0",
        defaults={"status": "upcoming", "notes": "Baseline model for wheat, rice, maize and mango. Planned for Sprint 3 (January 2027)."},
    )


class Migration(migrations.Migration):
    dependencies = [("aimodel", "0001_initial")]
    operations = [migrations.RunPython(add_first_model, migrations.RunPython.noop)]
