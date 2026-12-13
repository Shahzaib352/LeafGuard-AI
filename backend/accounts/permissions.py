"""Role checks for API endpoints. Example: permission_classes = [IsAdminRole]"""

from rest_framework.permissions import BasePermission


class HasRole(BasePermission):
    """Allows only signed-in users whose role is in allowed_roles."""

    allowed_roles: tuple = ()

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role in self.allowed_roles)


class IsAdminRole(HasRole):
    allowed_roles = ("admin",)


class IsExpertRole(HasRole):
    allowed_roles = ("expert", "admin")
