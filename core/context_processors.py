from dataclasses import dataclass

from django.urls import reverse


@dataclass(frozen=True)
class NavItem:
    label: str
    url_name: str
    icon: str
    match: str  # namespace or full view name that marks this item active

    @property
    def url(self) -> str:
        return reverse(self.url_name)


APP_NAV = (
    NavItem("Dashboard", "pages:dashboard", "home", "pages:dashboard"),
    NavItem("Free Lessons", "lessons:index", "book-open", "lessons"),
    NavItem("Training Plans", "training:list", "calendar-weeks", "training"),
    NavItem("Workout List", "workouts:list", "bulletlist", "workouts"),
    NavItem("Food Planner", "nutrition:planner", "apple", "nutrition"),
    NavItem("Subscription", "accounts:subscription", "crown", "accounts:subscription"),
    NavItem("Profile", "accounts:profile", "user", "accounts:profile"),
)


def site(request):
    match = getattr(request, "resolver_match", None)
    active = ""
    if match is not None:
        active_items = [item for item in APP_NAV if item.match in (match.view_name, match.namespace)]
        active = active_items[0].url_name if active_items else ""
    return {"SITE_NAME": "GYM PREDATOR", "app_nav": APP_NAV, "active_nav": active}
