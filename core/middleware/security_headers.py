from django.conf import settings


class SecurityHeadersMiddleware:
    """Adds CSP and other hardening headers that Django does not set itself."""

    PERMISSIONS_POLICY = "camera=(), microphone=(), geolocation=(), payment=(), usb=()"

    def __init__(self, get_response):
        self.get_response = get_response
        policy = settings.CONTENT_SECURITY_POLICY
        self.csp = self._build(policy)
        admin_policy = {**policy, "style-src": [*policy["style-src"], "'unsafe-inline'"]}
        self.admin_csp = self._build(admin_policy)

    @staticmethod
    def _build(policy: dict[str, list[str]]) -> str:
        return "; ".join(f"{directive} {' '.join(sources)}" for directive, sources in policy.items())

    def __call__(self, request):
        response = self.get_response(request)
        is_admin = request.path.startswith("/admin/")
        response.headers.setdefault("Content-Security-Policy", self.admin_csp if is_admin else self.csp)
        response.headers.setdefault("Permissions-Policy", self.PERMISSIONS_POLICY)
        response.headers.setdefault("Cross-Origin-Resource-Policy", "same-origin")
        return response
