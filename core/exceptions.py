"""Domain exceptions raised by services and repositories.

Views never need try/except for ``NotFoundError``: it subclasses ``Http404``, so
Django renders the 404 page automatically. ``ServiceError`` carries a message
that is safe to show to the user.
"""

from django.http import Http404


class ServiceError(Exception):
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class NotFoundError(ServiceError, Http404):
    def __init__(self, message: str = "That item does not exist."):
        super().__init__(message)


class BusinessRuleError(ServiceError):
    """An operation was understood but is not allowed (e.g. duplicate email)."""
