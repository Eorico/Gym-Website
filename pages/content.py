"""Static marketing content for the landing page (from the original 2024 site)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Trainer:
    name: str
    image: str
    hours: str
    bio: str


@dataclass(frozen=True)
class Feature:
    title: str
    text: str
    icon: str


TRAINERS = (
    Trainer("Ico", "pixel/trainers/ico.png", "9 AM - 5 PM",
            "Strength training and endurance building, with personalized plans for every goal."),
    Trainer("David", "pixel/trainers/david.png", "10 AM - 6 PM",
            "High-intensity interval training expert. Burns fat and builds muscle, fast."),
    Trainer("E-bum", "pixel/trainers/ebum.png", "8 AM - 4 PM",
            "Bodybuilding champion focused on muscle development and fat loss."),
)

FEATURES = (
    Feature("Gym Atmosphere", "A supportive, inclusive place where beginners and veterans level up together.", "heart"),
    Feature("Gym Trainers", "Certified coaches who build safe, personalized programs around you.", "trophy"),
    Feature("Quality Equipment", "State-of-the-art machines and free weights, maintained to the highest standard.", "gear"),
    Feature("Pro-Friendly", "Athletes and coaches from every background are welcome to train here.", "star"),
)

CONTACT = {
    "hours": "7 AM to 8 PM / Mon-Sun",
    "location": "Queensrow West 3, Bacoor, Cavite",
}
