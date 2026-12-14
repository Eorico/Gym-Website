import logging

from django.conf import settings
from django.shortcuts import render

from core.cache import RateLimiter
from core.utils.http import get_client_ip

logger = logging.getLogger("gym")


class RateLimitMiddleware:
    """Every request is rate limited in 2-minute windows.

    1. A global budget per client (user id when signed in, otherwise IP) for all requests.
    2. A stricter budget per IP for sensitive POSTs (login, signup, password reset, contact).

    Static files are served by WhiteNoise earlier in the stack and are not counted.
    A blocked client waits until the current 2-minute window ends (``Retry-After``).
    """

    def __init__(self, get_response, limiter: RateLimiter | None = None):
        self.get_response = get_response
        self._limiter = limiter

    @property
    def limiter(self) -> RateLimiter:
        if self._limiter is None:
            self._limiter = RateLimiter()
        return self._limiter

    def __call__(self, request):
        limit, window = settings.GLOBAL_RATE_LIMIT
        result = self.limiter.hit(f"all:{self._client_key(request)}", limit, window)
        request.rate_limit = result
        if not result.allowed:
            return self._too_many(request, result, "all requests")
        response = self.get_response(request)
        response["X-RateLimit-Limit"] = str(result.limit)
        response["X-RateLimit-Remaining"] = str(result.remaining)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        if request.method != "POST" or request.resolver_match is None:
            return None
        view_name = request.resolver_match.view_name
        rule = settings.RATE_LIMITS.get(view_name)
        if rule is None:
            return None
        limit, window = rule
        result = self.limiter.hit(f"{view_name}:{get_client_ip(request)}", limit, window)
        return None if result.allowed else self._too_many(request, result, view_name)

    @staticmethod
    def _client_key(request) -> str:
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated:
            return f"user:{user.pk}"
        return f"ip:{get_client_ip(request)}"

    @staticmethod
    def _too_many(request, result, scope: str):
        logger.warning("Rate limit hit (%s) from %s", scope, get_client_ip(request))
        response = render(request, "errors/429.html", {"retry_after": result.retry_after}, status=429)
        response["Retry-After"] = str(result.retry_after)
        response["X-RateLimit-Limit"] = str(result.limit)
        response["X-RateLimit-Remaining"] = "0"
        return response
