"""Subscription plan catalogue. Subscriptions are a mock: no payment is taken."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SubscriptionPlan:
    code: str
    name: str
    price_php: int
    period: str
    perks: tuple[str, ...]
    icon: str
    highlight: bool = False

    @property
    def is_free(self) -> bool:
        return self.price_php == 0


PLANS: tuple[SubscriptionPlan, ...] = (
    SubscriptionPlan("free", "Rookie", 0, "forever",
                     ("All free lessons", "Training plan builder", "Food grams planner", "Workout lists"), "star"),
    SubscriptionPlan("day", "Day Pass", 100, "per day",
                     ("Access to all gym equipment", "Unlimited training time", "Student discount"), "zap"),
    SubscriptionPlan("monthly", "Pro Member", 1500, "per month",
                     ("Access to all gym equipment", "Unlimited training time", "Student discount",
                      "Free personal trainer"), "trophy", highlight=True),
    SubscriptionPlan("vip", "VIP Legend", 5000, "per 6 months",
                     ("Access to all gym equipment", "Unlimited training time", "Student discount",
                      "Priority trainer booking"), "crown"),
)

PLAN_BY_CODE = {plan.code: plan for plan in PLANS}
PLAN_CHOICES = [(plan.code, plan.name) for plan in PLANS]
DEFAULT_PLAN = "free"
