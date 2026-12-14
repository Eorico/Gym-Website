import datetime as dt

from django.utils import timezone


def parse_iso_date(value: str | None, default: dt.date | None = None) -> dt.date:
    """Parse YYYY-MM-DD from untrusted input, falling back to today."""
    try:
        return dt.date.fromisoformat(value) if value else (default or timezone.localdate())
    except ValueError:
        return default or timezone.localdate()
