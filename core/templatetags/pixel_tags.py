from functools import lru_cache
from pathlib import Path

from django import template
from django.conf import settings
from django.utils.html import escape
from django.utils.safestring import mark_safe

register = template.Library()
ICON_DIR = Path(settings.BASE_DIR) / "templates" / "icons"


@lru_cache(maxsize=64)
def _read_icon(name: str) -> str:
    path = (ICON_DIR / f"{name}.svg").resolve()
    if path.parent != ICON_DIR.resolve() or not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


@register.simple_tag
def icon(name: str, css: str = "size-5") -> str:
    """Inline a pixel icon from templates/icons (trusted, project-owned SVGs only)."""
    svg = _read_icon(name)
    return mark_safe(svg.replace("<svg ", f'<svg class="{escape(css)}" ', 1)) if svg else ""


@register.filter
def percent(value, total) -> int:
    try:
        return max(0, min(100, round(float(value) / float(total) * 100)))
    except (TypeError, ValueError, ZeroDivisionError):
        return 0


@register.inclusion_tag("components/field.html")
def field(bound_field, hint: str = ""):
    return {"field": bound_field, "hint": hint}


@register.filter
def thousands(value) -> str:
    try:
        return f"{int(value):,}"
    except (TypeError, ValueError):
        return str(value)


WEEKDAY_LABELS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


@register.inclusion_tag("training/_week_strip.html")
def week_strip(days):
    """Seven cells, lit up for each weekday that has a session."""
    by_day = {day.weekday: day for day in days}
    return {"cells": [(label, by_day.get(index)) for index, label in enumerate(WEEKDAY_LABELS)]}


@register.filter
def has(collection, item) -> bool:
    """``{% with done=ids|has:obj.pk %}`` - membership test usable inside {% with %}."""
    try:
        return item in collection
    except TypeError:
        return False
