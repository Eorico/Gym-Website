from django.db import migrations


def seed(apps, schema_editor):
    from nutrition.seed import seed_foods

    seed_foods(apps.get_model("nutrition", "FoodItem"))


class Migration(migrations.Migration):
    dependencies = [("nutrition", "0001_initial")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
