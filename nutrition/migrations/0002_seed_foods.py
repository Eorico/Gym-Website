"""Seed a starter food catalogue (approximate macros per 100 g)."""

from django.db import migrations

# name, kcal, protein, carbs, fat  (per 100 g)
FOODS = [
    ("Almonds", 579, 21.2, 21.6, 49.9),
    ("Apple", 52, 0.3, 13.8, 0.2),
    ("Avocado", 160, 2.0, 8.5, 14.7),
    ("Banana", 89, 1.1, 22.8, 0.3),
    ("Beef, lean ground (cooked)", 250, 26.0, 0.0, 15.0),
    ("Broccoli", 34, 2.8, 6.6, 0.4),
    ("Brown rice (cooked)", 112, 2.3, 23.5, 0.8),
    ("Chicken breast (cooked)", 165, 31.0, 0.0, 3.6),
    ("Cottage cheese", 98, 11.1, 3.4, 4.3),
    ("Egg, whole", 143, 12.6, 0.7, 9.5),
    ("Egg white", 52, 10.9, 0.7, 0.2),
    ("Greek yogurt, plain non-fat", 59, 10.2, 3.6, 0.4),
    ("Mango", 60, 0.8, 15.0, 0.4),
    ("Milk, whole", 61, 3.2, 4.8, 3.3),
    ("Oats (dry)", 389, 16.9, 66.3, 6.9),
    ("Olive oil", 884, 0.0, 0.0, 100.0),
    ("Pasta (cooked)", 158, 5.8, 30.9, 0.9),
    ("Peanut butter", 588, 25.1, 20.0, 50.4),
    ("Salmon (cooked)", 206, 22.1, 0.0, 12.4),
    ("Sweet potato (baked)", 90, 2.0, 20.7, 0.2),
    ("Tilapia (cooked)", 128, 26.2, 0.0, 2.7),
    ("Tofu, firm", 144, 17.3, 2.8, 8.7),
    ("Tuna, canned in water", 116, 25.5, 0.0, 0.8),
    ("Whey protein powder", 400, 80.0, 8.0, 6.0),
    ("White rice (cooked)", 130, 2.7, 28.2, 0.3),
    ("Whole wheat bread", 247, 13.0, 41.0, 3.4),
]


def seed(apps, schema_editor):
    FoodItem = apps.get_model("nutrition", "FoodItem")
    for name, kcal, protein, carbs, fat in FOODS:
        FoodItem.objects.update_or_create(
            owner=None, name=name, defaults={"kcal": kcal, "protein": protein, "carbs": carbs, "fat": fat})


def unseed(apps, schema_editor):
    apps.get_model("nutrition", "FoodItem").objects.filter(owner=None, name__in=[f[0] for f in FOODS]).delete()


class Migration(migrations.Migration):
    dependencies = [("nutrition", "0001_initial")]
    operations = [migrations.RunPython(seed, unseed)]
