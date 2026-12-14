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


ADMIN_NAV = (
    NavItem("Overview", "backoffice:dashboard", "chart", "backoffice:dashboard"),
    NavItem("User Accounts", "backoffice:users", "user", "backoffice:user"),
    NavItem("Subscriptions", "backoffice:subscriptions", "crown", "backoffice:subscriptions"),
    NavItem("My Profile", "accounts:profile", "shield", "accounts:profile"),
)


def site(request):
    from pages.content import CONTACT

    from accounts.rbac import Role, home_url_name, role_of

    user = getattr(request, "user", None)
    role = role_of(user) if user is not None else ""
    nav = ADMIN_NAV if role == Role.ADMIN else APP_NAV
    match = getattr(request, "resolver_match", None)
    active = ""
    if match is not None:
        names = (match.view_name, match.namespace)
        active_items = [item for item in nav if item.match in names or item.url_name == match.view_name]
        active = active_items[0].url_name if active_items else ""
    return {
        "SITE_NAME": "GYM PREDATOR",
        "SITE_CONTACT": CONTACT,
        "app_nav": nav,
        "active_nav": active,
        "is_admin": role == Role.ADMIN,
        "home_url_name": home_url_name(user) if role else "pages:dashboard",
    }
