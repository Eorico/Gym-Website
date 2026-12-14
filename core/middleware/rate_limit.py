import logging

from django.conf import settings
from django.shortcuts import render

from core.cache import RateLimiter
from core.utils.http import get_client_ip

logger = logging.getLogger("gym")


class RateLimitMiddleware:
    """Throttles POSTs to sensitive views (login, signup, password reset, contact) per IP."""

    def __init__(self, get_response, limiter: RateLimiter | None = None):
        self.get_response = get_response
        self.limiter = limiter or RateLimiter()

    def __call__(self, request):
        return self.get_response(request)

    def process_view(self, request, view_func, view_args, view_kwargs):
        if request.method != "POST" or request.resolver_match is None:
            return None
        view_name = request.resolver_match.view_name
        rule = settings.RATE_LIMITS.get(view_name)
        if rule is None:
            return None
        limit, window = rule
        ip = get_client_ip(request)
        result = self.limiter.hit(f"{view_name}:{ip}", limit, window)
        if result.allowed:
            return None
        logger.warning("Rate limit hit for %s from %s", view_name, ip)
        response = render(request, "errors/429.html", {"retry_after": result.retry_after}, status=429)
        response["Retry-After"] = str(result.retry_after)
        return response
