"""Seed the free lesson catalogue carried over from the original 2024 lesson pages."""

from django.db import migrations

# (slug, name, tagline, cover, badge, [(slug, name, description, media), ...])
CATALOG = [
    [
        "chest",
        "Chest",
        "Master your chest exercises with these effective workouts",
        "pixel/img/chest.png",
        "pixel/img/chestlogo.png",
        [
            [
                "bench-press",
                "Bench Press",
                "The bench press is a classic chest exercise that targets the pectoralis major. It's great for building upper body strength and mass.",
                "pixel/gif/barbell-bench-press.gif"
            ],
            [
                "dumbbell-chest-press",
                "Dumbbell Chest Press",
                "This exercise uses dumbbells to engage the chest muscles while also providing a greater range of motion compared to the barbell press.",
                "pixel/gif/dumbbell-press.gif"
            ],
            [
                "push-ups",
                "Push-ups",
                "Push-ups are a bodyweight exercise that targets the chest, shoulders, and triceps. They are a great way to build strength with no equipment needed.",
                "pixel/gif/push-up.gif"
            ],
            [
                "chest-dips",
                "Chest Dips",
                "Chest dips are a compound movement that work the chest, shoulders, and triceps. They are great for building strength and definition.",
                "pixel/gif/chest-dip.gif"
            ],
            [
                "incline-bench-press",
                "Incline Bench Press",
                "The incline bench press targets the upper chest and shoulders. This variation is great for adding size and definition to the upper chest region.",
                "pixel/gif/incline-press.gif"
            ],
            [
                "chest-flyes",
                "Chest Flyes",
                "Chest flyes involve bringing the arms together in a wide arc, targeting the chest muscles. This isolation exercise is great for sculpting the chest.",
                "pixel/gif/flyes.gif"
            ]
        ]
    ],
    [
        "back",
        "Back",
        "Strengthen and define your back with these top exercises",
        "pixel/img/back.png",
        "pixel/img/backlogo.png",
        [
            [
                "deadlifts",
                "Deadlifts",
                "Deadlifts are a compound movement that targets the lower back, glutes, and hamstrings. They are one of the most effective strength-building exercises.",
                "pixel/gif/deadlift.gif"
            ],
            [
                "lat-pulldowns",
                "Lat Pulldowns",
                "Lat pulldowns are great for targeting the latissimus dorsi muscles. They help develop width and strength in the upper back.",
                "pixel/gif/lat-pulldown.gif"
            ],
            [
                "barbell-rows",
                "Barbell Rows",
                "Barbell rows are a great compound exercise that targets the upper back and rear delts, helping build overall back strength.",
                "pixel/gif/barbelrow.gif"
            ],
            [
                "t-bar-rows",
                "T-Bar Rows",
                "T-Bar rows target the middle back and are great for adding thickness to the back. Use a wide grip to engage more of the rear delts.",
                "pixel/gif/t-bar-row.gif"
            ],
            [
                "pull-ups",
                "Pull-ups",
                "Pull-ups are a bodyweight exercise that primarily works the lats and the biceps. They are excellent for building overall back strength and size.",
                "pixel/gif/pullups.gif"
            ],
            [
                "seated-rows",
                "Seated Rows",
                "Seated rows are a great exercise to focus on the mid-back, helping develop thickness and strength in the upper back.",
                "pixel/gif/seated-cable-row.gif"
            ]
        ]
    ],
    [
        "arms",
        "Arms",
        "Build your arms with these effective biceps, triceps, and forearm exercises",
        "pixel/img/arms.png",
        "pixel/img/armslogo.png",
        [
            [
                "bicep-curls",
                "Bicep Curls",
                "Bicep curls are a fundamental exercise for building arm strength and size. They target the biceps brachii and forearms, helping to develop your upper arms.",
                "pixel/gif/wide-grip-barbell-curl.gif"
            ],
            [
                "tricep-dips",
                "Tricep Dips",
                "Tricep dips are a bodyweight exercise that targets the triceps, helping to define and strengthen the back of the upper arm.",
                "pixel/gif/triceps-dips.gif"
            ],
            [
                "hammer-curls",
                "Hammer Curls",
                "Hammer curls are a variation of the bicep curl that also target the forearms, building both the biceps and forearm strength.",
                "pixel/gif/hammer-curls.gif"
            ],
            [
                "tricep-pushdowns",
                "Tricep Pushdowns",
                "Tricep pushdowns are performed using a cable machine, targeting the triceps with a focus on the long head of the muscle.",
                "pixel/gif/tricep-pushdown.gif"
            ],
            [
                "close-grip-bench-press",
                "Close-grip Bench Press",
                "The close-grip bench press is a variation of the traditional bench press that targets the triceps more than the chest.",
                "pixel/gif/close-grip-bench-press.gif"
            ],
            [
                "preacher-curls",
                "Preacher Curls",
                "Preacher curls are an excellent exercise for isolating the biceps. They help prevent swinging and focus on the muscle's contraction.",
                "pixel/gif/8preacher-curl.gif"
            ]
        ]
    ],
    [
        "abs",
        "Abs & Core",
        "Strengthen and define your core with these top ab exercises",
        "pixel/img/abs.png",
        "pixel/img/abslogo.png",
        [
            [
                "crunches",
                "Crunches",
                "Crunches are a simple yet effective exercise that targets the upper abdominals. Focus on controlled movements to maximize engagement.",
                "pixel/gif/crunches.gif"
            ],
            [
                "leg-raises",
                "Leg Raises",
                "Leg raises primarily target the lower abdominals and help improve overall core strength. Keep your movements controlled to engage your core fully.",
                "pixel/gif/lying-leg-raise.gif"
            ],
            [
                "planks",
                "Planks",
                "Planks are an isometric exercise that engages your entire core. Hold the position for as long as possible to build endurance and strength.",
                "pixel/gif/plank.png"
            ],
            [
                "bicycle-crunches",
                "Bicycle Crunches",
                "Bicycle crunches are great for engaging the obliques and upper abs. Perform slow, controlled movements to target the core muscles effectively.",
                "pixel/gif/bicycle-crunch.gif"
            ],
            [
                "russian-twists",
                "Russian Twists",
                "Russian twists are great for building strength in the obliques and improving rotational core stability. Use a weight for added resistance.",
                "pixel/gif/russiantwist.gif"
            ],
            [
                "mountain-climbers",
                "Mountain Climbers",
                "Mountain climbers are a full-body exercise that also targets the core, improving cardiovascular endurance while engaging the abs.",
                "pixel/gif/mountain-climbers.gif"
            ]
        ]
    ],
    [
        "legs",
        "Legs",
        "Strengthen and sculpt your legs with these effective exercises",
        "pixel/img/legs.png",
        "pixel/img/legslogo.png",
        [
            [
                "squats",
                "Squats",
                "Squats are one of the most effective exercises for building overall leg strength. They target the quads, hamstrings, glutes, and core.",
                "pixel/gif/squats.gif"
            ],
            [
                "lunges",
                "Lunges",
                "Lunges are a great unilateral exercise that targets the quads, hamstrings, and glutes, improving balance and stability.",
                "pixel/gif/dumbbell-lunges.gif"
            ],
            [
                "leg-press",
                "Leg Press",
                "The leg press is a machine-based exercise that targets the quads, hamstrings, and glutes, allowing you to lift heavy weights safely.",
                "pixel/gif/legpress.gif"
            ],
            [
                "deadlifts",
                "Deadlifts",
                "Deadlifts target the hamstrings, glutes, and lower back. It's a compound movement that strengthens the posterior chain.",
                "pixel/gif/deadlift.gif"
            ],
            [
                "bulgarian-split-squats",
                "Bulgarian Split Squats",
                "Bulgarian split squats are an advanced single-leg exercise that focuses on the quads, hamstrings, and glutes. They also improve balance and stability.",
                "pixel/gif/bulgarian.gif"
            ],
            [
                "calf-raises",
                "Calf Raises",
                "Calf raises target the calves and help improve lower leg strength and stability, making them an essential part of any leg workout.",
                "pixel/gif/dumbbell-calf-raise.gif"
            ]
        ]
    ],
    [
        "full-body",
        "Full Body",
        "Get stronger and fitter with these all-around full body exercises",
        "pixel/img/cardio.png",
        "pixel/img/fullbody.png",
        [
            [
                "burpees",
                "Burpees",
                "Burpees are a full-body exercise that targets the chest, arms, legs, and core. It also improves cardiovascular endurance.",
                "pixel/gif/burpees.gif"
            ],
            [
                "push-ups",
                "Push-Ups",
                "Push-ups are a classic upper body exercise that primarily targets the chest, shoulders, and triceps. They also engage the core.",
                "pixel/gif/push-up.gif"
            ],
            [
                "jump-squats",
                "Jump Squats",
                "Jump squats are a plyometric exercise that works the quads, hamstrings, glutes, and calves, while also increasing explosive power.",
                "pixel/gif/anim-jump-squats.gif"
            ],
            [
                "mountain-climbers",
                "Mountain Climbers",
                "Mountain climbers are a high-intensity exercise that targets the core, legs, and arms while also boosting cardiovascular endurance.",
                "pixel/gif/mountain-climbers.gif"
            ],
            [
                "deadlifts",
                "Deadlifts",
                "Deadlifts work the posterior chain, engaging the hamstrings, glutes, lower back, and core. It's a highly effective compound movement.",
                "pixel/gif/deadlift.gif"
            ],
            [
                "kettlebell-swings",
                "Kettlebell Swings",
                "Kettlebell swings are a dynamic movement that works the hips, glutes, quads, hamstrings, and core, while also improving power and endurance.",
                "pixel/gif/anim-kettlebell-swings.gif"
            ]
        ]
    ]
]


def seed(apps, schema_editor):
    Category = apps.get_model("lessons", "Category")
    Exercise = apps.get_model("lessons", "Exercise")
    for order, (slug, name, tagline, cover, badge, exercises) in enumerate(CATALOG):
        category, _ = Category.objects.update_or_create(
            slug=slug, defaults={"name": name, "tagline": tagline, "cover": cover, "badge": badge, "order": order})
        for position, (ex_slug, ex_name, description, media) in enumerate(exercises):
            Exercise.objects.update_or_create(
                category=category, slug=ex_slug,
                defaults={"name": ex_name, "description": description, "media": media, "order": position})


def unseed(apps, schema_editor):
    apps.get_model("lessons", "Category").objects.filter(slug__in=[row[0] for row in CATALOG]).delete()


class Migration(migrations.Migration):
    dependencies = [("lessons", "0001_initial")]
    operations = [migrations.RunPython(seed, unseed)]
