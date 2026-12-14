from django.db import migrations


def seed(apps, schema_editor):
    from lessons.seed import seed_catalog

    seed_catalog(apps.get_model("lessons", "Category"), apps.get_model("lessons", "Exercise"))


class Migration(migrations.Migration):
    dependencies = [("lessons", "0001_initial")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
