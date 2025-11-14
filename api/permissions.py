from django.conf import settings
from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminOrReadOnly(BasePermission):
    """
    Allow read-only access for authenticated users and restrict write operations
    to staff members.
    """

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return request.user and request.user.is_authenticated
        return request.user and request.user.is_staff


class HasSmartLockAPIKey(BasePermission):
    """Simple header-based API key permission used by lock service webhooks."""

    keyword = "X-LOCK-API-KEY"

    def has_permission(self, request, view):
        expected_key = settings.SMART_LOCK_API_KEY
        if not expected_key:
            # Development fallback
            return True
        provided = request.headers.get(self.keyword)
        return provided == expected_key


