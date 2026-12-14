from dataclasses import dataclass


@dataclass(frozen=True)
class DifficultyLevel:
    name: str
    scheme: str
    tips: tuple[str, ...]
    icon: str


# Shared by every lesson (from the original 2024 "Workout Details" modal).
DIFFICULTY_LEVELS = (
    DifficultyLevel("Beginner", "3 sets x 12 reps",
                    ("Focus on learning proper form and control.",
                     "Use lighter weights to build endurance and technique."), "star"),
    DifficultyLevel("Intermediate", "4 sets x 8-10 reps",
                    ("Increase weight slightly to challenge strength.",
                     "Maintain proper form and gradually reduce rest times between sets."), "zap"),
    DifficultyLevel("Veteran", "5 sets x 5-6 reps",
                    ("Use heavier weights to focus on maximum strength.",
                     "Increase intensity with shorter rest intervals.",
                     "Add pause reps (pause at the bottom of the lift) for more time under tension."), "fire"),
)
