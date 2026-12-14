from django.utils.cache import patch_cache_control


class PrivatePageCacheMiddleware:
    """Stops browsers/proxies from storing pages rendered for a signed-in user,
    so private data is not shown via the back button after logout."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated and not response.has_header("Cache-Control"):
            patch_cache_control(response, private=True, no_store=True)
        return response
