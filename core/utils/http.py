from django.conf import settings


def get_client_ip(request) -> str:
    """Client IP. X-Forwarded-For is trusted only behind a known proxy (e.g. Render)."""
    if getattr(settings, "TRUST_X_FORWARDED_FOR", False):
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
        if forwarded:
            return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "0.0.0.0")
